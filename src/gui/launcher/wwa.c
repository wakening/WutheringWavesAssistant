#include <windows.h>
#include <io.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

#pragma comment(lib, "User32.lib")

// 重启限流：10 分钟窗口内最多 20 次重启
#define RESTART_WINDOW_MS  (10 * 60 * 1000)
#define RESTART_MAX_COUNT  20

static BOOL FileExistsW(const wchar_t *path)
{
    return _waccess(path, 0) == 0;
}

// 命令行模式下启动器忽略 Ctrl+C / Ctrl+Break，让信号只交给 python 处理；
// 启动器继续 WaitForSingleObject，等 python 真的退出后再带着它的退出码返回。
static BOOL WINAPI ConsoleCtrlHandler(DWORD ctrlType)
{
    if (ctrlType == CTRL_C_EVENT || ctrlType == CTRL_BREAK_EVENT)
        return TRUE;

    return FALSE;
}

// 从 conda.exe / conda.bat 的路径推出 conda 根目录，
// 再拼出 <根目录>\envs\<envName>\python.exe。
static BOOL PythonFromCondaLauncher(
    const wchar_t *launcher,
    const wchar_t *envName,
    wchar_t *out,
    size_t outCap)
{
    wchar_t root[MAX_PATH];

    if (launcher == NULL || launcher[0] == L'\0' ||
        wcscpy_s(root, MAX_PATH, launcher) != 0)
    {
        return FALSE;
    }

    // 去掉 conda.exe / conda.bat 文件名
    wchar_t *slash = wcsrchr(root, L'\\');

    if (slash == NULL)
        return FALSE;

    *slash = L'\0';

    // 去掉 Scripts / condabin 这一层，得到 conda 根目录
    wchar_t *leaf = wcsrchr(root, L'\\');

    if (leaf != NULL &&
        (_wcsicmp(leaf + 1, L"Scripts") == 0 ||
         _wcsicmp(leaf + 1, L"condabin") == 0))
    {
        *leaf = L'\0';
    }

    if (swprintf_s(
            out, outCap,
            L"%ls\\envs\\%ls\\python.exe",
            root, envName) < 0)
    {
        return FALSE;
    }

    return FileExistsW(out);
}

static BOOL PythonFromCondaRoot(
    const wchar_t *root,
    wchar_t *out,
    size_t outCap)
{
    wchar_t candidate[MAX_PATH];

    if (root == NULL || root[0] == L'\0')
        return FALSE;

    if (swprintf_s(
            candidate, MAX_PATH,
            L"%ls\\envs\\wwa-cuda\\python.exe",
            root) < 0)
    {
        return FALSE;
    }

    if (!FileExistsW(candidate))
        return FALSE;

    return wcscpy_s(out, outCap, candidate) == 0;
}

// 为命令行模式找一个可直接 CreateProcess 的 python.exe：
// 项目自带的 > conda 环境 wwa-cuda 的 > 当前 PATH 里的 python。
// 不再经过 PowerShell / conda run，避免多出来的控制台窗口。
static BOOL ResolveCliPython(wchar_t *out, size_t outCap)
{
    if (FileExistsW(L"py312\\python.exe"))
        return wcscpy_s(out, outCap, L"py312\\python.exe") == 0;

    wchar_t buf[MAX_PATH];
    DWORD n = GetEnvironmentVariableW(L"CONDA_EXE", buf, MAX_PATH);

    if (n > 0 && n < MAX_PATH &&
        PythonFromCondaLauncher(buf, L"wwa-cuda", out, outCap))
    {
        return TRUE;
    }

    n = SearchPathW(NULL, L"conda.exe", NULL, MAX_PATH, buf, NULL);

    if (n > 0 && n < MAX_PATH &&
        PythonFromCondaLauncher(buf, L"wwa-cuda", out, outCap))
    {
        return TRUE;
    }

    // 常见安装位置
    static const wchar_t *envVars[] = {
        L"USERPROFILE", L"LOCALAPPDATA", L"ProgramData"
    };
    static const wchar_t *dirNames[] = {
        L"miniconda3", L"anaconda3", L"miniforge3", L"mambaforge"
    };

    for (int i = 0; i < (int)(sizeof(envVars) / sizeof(envVars[0])); i++)
    {
        wchar_t base[MAX_PATH];
        DWORD len = GetEnvironmentVariableW(envVars[i], base, MAX_PATH);

        if (len == 0 || len >= MAX_PATH)
            continue;

        for (int j = 0; j < (int)(sizeof(dirNames) / sizeof(dirNames[0])); j++)
        {
            wchar_t root[MAX_PATH];

            if (swprintf_s(
                    root, MAX_PATH,
                    L"%ls\\%ls",
                    base, dirNames[j]) > 0 &&
                PythonFromCondaRoot(root, out, outCap))
            {
                return TRUE;
            }
        }
    }

    // 当前终端 PATH 里的 python.exe（激活的 conda / venv）
    n = SearchPathW(NULL, L"python.exe", NULL, (DWORD)outCap, out, NULL);

    // 跳过 Microsoft Store 的 python.exe 占位程序
    if (n > 0 && n < outCap && wcsstr(out, L"\\WindowsApps\\") == NULL)
        return TRUE;

    return FALSE;
}

// 启动更新脚本；失败时统一弹窗
static BOOL LaunchUpdater(const wchar_t *root, int updateArg)
{
    wchar_t tempDir[MAX_PATH];
    wchar_t source[MAX_PATH];
    wchar_t target[MAX_PATH];
    wchar_t cmdline[MAX_PATH * 3];

    if (swprintf_s(
            tempDir, MAX_PATH,
            L"%ls\\temp\\update", root) < 0 ||
        swprintf_s(
            source, MAX_PATH,
            L"%ls\\scripts\\update.bat", root) < 0 ||
        swprintf_s(
            target, MAX_PATH,
            L"%ls\\update.bat", tempDir) < 0)
    {
        goto failed;
    }

    // 创建 temp\update 目录；已存在则继续
    if (!CreateDirectoryW(tempDir, NULL) &&
        GetLastError() != ERROR_ALREADY_EXISTS)
    {
        goto failed;
    }

    // 确保路径确实是目录
    DWORD attrs = GetFileAttributesW(tempDir);

    if (attrs == INVALID_FILE_ATTRIBUTES ||
        !(attrs & FILE_ATTRIBUTE_DIRECTORY))
    {
        goto failed;
    }

    // 覆盖复制更新脚本
    if (!CopyFileW(source, target, FALSE))
        goto failed;

    // 将个位数参数传递给 update.bat
    // /k：脚本执行结束后保留控制台窗口
    if (swprintf_s(
            cmdline, MAX_PATH * 3,
            L"cmd.exe /k \"\"%ls\" %d\"",
            target, updateArg) < 0)
    {
        goto failed;
    }

    STARTUPINFOW si = { 0 };
    PROCESS_INFORMATION pi = { 0 };
    si.cb = sizeof(si);

    if (!CreateProcessW(
            NULL,
            cmdline,
            NULL,
            NULL,
            FALSE,
            CREATE_NEW_CONSOLE,
            NULL,
            root,
            &si,
            &pi))
    {
        goto failed;
    }

    CloseHandle(pi.hProcess);
    CloseHandle(pi.hThread);

    return TRUE;

failed:
    MessageBoxW(
        NULL,
        L"Failed to start updater.",
        L"Error",
        MB_OK | MB_ICONERROR
    );

    return FALSE;
}

// 启动 Python（优先项目自带）或 Conda，并等待其退出。
// pythonExe：GUI 模式传 pythonw.exe，命令行模式传同目录的 python.exe。
// args：要追加到 main.py 后面的原始参数（可为空字符串）。
// cliMode：TRUE 表示带参数运行，只返回退出码，不弹窗启动更新/重启流程。
// 成功拿到退出码返回 TRUE 并写入 *pExitCode；
// 启动失败返回 FALSE（已弹窗）。
static BOOL RunApp(
    const wchar_t *pythonExe,
    const wchar_t *args,
    BOOL cliMode,
    DWORD *pExitCode)
{
    STARTUPINFOW si = { 0 };
    PROCESS_INFORMATION pi = { 0 };
    si.cb = sizeof(si);

    wchar_t cmdline[32768];

    if (_waccess(pythonExe, 0) == 0)
    {
        int written = args[0] != L'\0'
            ? swprintf_s(
                  cmdline, 32768,
                  L"\"%ls\" main.py %ls",
                  pythonExe, args)
            : swprintf_s(
                  cmdline, 32768,
                  L"\"%ls\" main.py",
                  pythonExe);

        if (written < 0)
        {
            MessageBoxW(
                NULL,
                L"Failed to build Python command line.",
                L"Error",
                MB_OK | MB_ICONERROR
            );
            return FALSE;
        }

        if (!CreateProcessW(
                pythonExe,
                cmdline,
                NULL,
                NULL,
                FALSE,
                0,
                NULL,
                NULL,
                &si,
                &pi))
        {
            wchar_t msg[256];

            swprintf_s(
                msg, 256,
                L"Failed to start Python.\nError code: %lu",
                GetLastError()
            );

            MessageBoxW(
                NULL,
                msg,
                L"Error",
                MB_OK | MB_ICONERROR
            );

            return FALSE;
        }
    }
    else if (cliMode)
    {
        // 命令行模式不使用 PowerShell / conda run，找不到解释器就直接报错
        MessageBoxW(
            NULL,
            L"Failed to locate Python for command line mode.",
            L"Error",
            MB_OK | MB_ICONERROR
        );

        return FALSE;
    }
    else
    {
        // GUI 模式保留原来的 Conda 回退逻辑（无窗口），并传递 Python 退出码
        wchar_t powershellCmd[] =
            L"powershell.exe -NoProfile -Command "
            L"\"conda run -n wwa-cuda python main.py; "
            L"$code = $LASTEXITCODE; "
            L"if ($null -eq $code) { exit 1 }; "
            L"exit $code\"";

        if (!CreateProcessW(
                NULL,
                powershellCmd,
                NULL,
                NULL,
                FALSE,
                CREATE_NO_WINDOW,
                NULL,
                NULL,
                &si,
                &pi))
        {
            wchar_t msg[256];

            swprintf_s(
                msg, 256,
                L"Failed to start conda.\nError code: %lu",
                GetLastError()
            );

            MessageBoxW(
                NULL,
                msg,
                L"Error",
                MB_OK | MB_ICONERROR
            );

            return FALSE;
        }
    }

    // 等待 Python / Conda 进程退出
    DWORD waitResult = WaitForSingleObject(
        pi.hProcess, INFINITE);

    DWORD exitCode = 0;
    BOOL gotExitCode = FALSE;

    if (waitResult == WAIT_OBJECT_0)
    {
        gotExitCode = GetExitCodeProcess(
            pi.hProcess, &exitCode);
    }

    CloseHandle(pi.hProcess);
    CloseHandle(pi.hThread);

    if (!gotExitCode)
        return FALSE;

    *pExitCode = exitCode;
    return TRUE;
}

// 重启限流：记录最近 RESTART_MAX_COUNT 次重启的时间戳（环形队列）
typedef struct
{
    ULONGLONG stamps[RESTART_MAX_COUNT];
    int count;      // 已记录数量（最多 RESTART_MAX_COUNT）
    int next;       // 下一个写入位置
} RestartLimiter;

// 尝试登记一次重启；允许返回 TRUE，超过限流返回 FALSE
static BOOL RestartLimiter_TryAcquire(RestartLimiter *lim)
{
    ULONGLONG now = GetTickCount64();

    // 清理窗口外的旧记录：只看环形队列里最老的那条
    if (lim->count == RESTART_MAX_COUNT)
    {
        int oldest = lim->next;  // 写满时 next 指向最老记录
        if (now - lim->stamps[oldest] >= RESTART_WINDOW_MS)
        {
            // 最老记录已出窗口，覆盖它即可
            lim->stamps[oldest] = now;
            lim->next = (lim->next + 1) % RESTART_MAX_COUNT;
            return TRUE;
        }
        // 写满且最老记录仍在窗口内，说明窗口内已达上限
        return FALSE;
    }

    // 未写满，直接追加
    lim->stamps[lim->next] = now;
    lim->next = (lim->next + 1) % RESTART_MAX_COUNT;
    lim->count++;
    return TRUE;
}

// 取 GetCommandLineW() 中程序名之后、未经改写的原始参数。
// 这样透传给 Python 时能完整保留用户的引号和转义。
static const wchar_t *GetRawArguments(void)
{
    const wchar_t *cmd = GetCommandLineW();

    while (*cmd == L' ' || *cmd == L'\t')
        cmd++;

    if (*cmd == L'"')
    {
        cmd++;
        while (*cmd != L'\0' && *cmd != L'"')
            cmd++;
        if (*cmd == L'"')
            cmd++;
    }
    else
    {
        while (*cmd != L'\0' && *cmd != L' ' && *cmd != L'\t')
            cmd++;
    }

    while (*cmd == L' ' || *cmd == L'\t')
        cmd++;

    return cmd;
}

// 无参数启动 GUI 时使用的环境变量标记：由终端里的 WWA.exe 派生出的
// 后台副本会带着它启动，从而不再重复派生。
#define GUI_BACKGROUND_VAR L"__WWA_LAUNCHER_BACKGROUND"

int wmain(int argc, wchar_t **argv)
{
    (void)argc;
    (void)argv;

    // 获取 WWA.exe 所在目录
    wchar_t exePath[MAX_PATH];
    wchar_t root[MAX_PATH] = { 0 };

    DWORD len = GetModuleFileNameW(
        NULL, exePath, MAX_PATH);

    if (len > 0 && len < MAX_PATH)
    {
        wchar_t *lastSlash = wcsrchr(exePath, L'\\');

        if (lastSlash != NULL)
        {
            *lastSlash = L'\0';

            if (swprintf_s(
                    root, MAX_PATH, L"%ls", exePath) >= 0)
            {
                SetCurrentDirectoryW(root);
            }
        }
    }

    // 优先使用项目自带的 Python
    const wchar_t *local_python = L"py312\\pythonw.exe";

    // 带参数：命令行模式，参数原样透传给 main.py，返回 Python 的退出码，
    // 不进入重启/更新循环。
    // 不带参数：保持原来的 GUI 启动流程。
    const wchar_t *args = GetRawArguments();

    if (*args != L'\0')
    {
        // pythonw.exe 没有标准输出，命令行模式直接找 python.exe。
        // 不经过 PowerShell / conda run，减少多余的控制台窗口。
        wchar_t cliPython[MAX_PATH];
        DWORD exitCode = 0;

        // 只在本进程安装自定义处理函数（不会被子进程继承），
        // 这样 Ctrl+C 时 WWA 不会被直接杀掉，而是等 python 结束。
        SetConsoleCtrlHandler(ConsoleCtrlHandler, TRUE);

        if (!ResolveCliPython(cliPython, MAX_PATH))
        {
            MessageBoxW(
                NULL,
                L"Failed to locate Python for command line mode.",
                L"Error",
                MB_OK | MB_ICONERROR
            );
            return 1;
        }

        if (!RunApp(cliPython, args, TRUE, &exitCode))
            return 1;

        return (int)exitCode;
    }

    // 无参数：GUI 模式。WWA.exe 现在是控制台子系统程序，
    // 从 PowerShell / cmd 启动时 PowerShell 会等待它，输出不会再和
    // PSReadLine 抢同一行；从资源管理器双击启动时则会新建控制台。
    wchar_t marker[8];
    BOOL background =
        GetEnvironmentVariableW(GUI_BACKGROUND_VAR, marker, 8) > 0;

    if (background)
    {
        // 这是派生的后台副本，清掉标记，后续子进程不再继承
        SetEnvironmentVariableW(GUI_BACKGROUND_VAR, NULL);
    }
    else if (GetConsoleWindow() != NULL)
    {
        DWORD consolePids[8];
        DWORD consoleCount = GetConsoleProcessList(consolePids, 8);

        if (consoleCount <= 1)
        {
            // 控制台是本进程独享的（双击 / 资源管理器启动）：隐藏窗口
            ShowWindow(GetConsoleWindow(), SW_HIDE);
            FreeConsole();
        }
        else
        {
            // 从已有终端启动：按 GUI 子系统原来的行为立即返回，
            // 由不带控制台窗口的后台副本继续负责重启 / 更新。
            wchar_t self[MAX_PATH];
            wchar_t cmdLine[MAX_PATH * 2];
            DWORD selfLen = GetModuleFileNameW(NULL, self, MAX_PATH);

            if (selfLen > 0 && selfLen < MAX_PATH &&
                swprintf_s(cmdLine, MAX_PATH * 2, L"\"%ls\"", self) > 0)
            {
                STARTUPINFOW bgSi = { 0 };
                PROCESS_INFORMATION bgPi = { 0 };
                bgSi.cb = sizeof(bgSi);

                SetEnvironmentVariableW(GUI_BACKGROUND_VAR, L"1");

                BOOL started = CreateProcessW(
                    self,
                    cmdLine,
                    NULL,
                    NULL,
                    FALSE,
                    CREATE_NO_WINDOW,
                    NULL,
                    root[0] != L'\0' ? root : NULL,
                    &bgSi,
                    &bgPi);

                SetEnvironmentVariableW(GUI_BACKGROUND_VAR, NULL);

                if (started)
                {
                    CloseHandle(bgPi.hProcess);
                    CloseHandle(bgPi.hThread);
                    return 0;
                }
            }

            // 派生失败则退回本进程直接运行 GUI 管理模式
        }
    }

    // 重启限流器（清零即 count=0, next=0）
    RestartLimiter limiter = { { 0 }, 0, 0 };

    // 启动 -> 等待 -> 根据退出码决定是否重启/更新
    for (;;)
    {
        DWORD exitCode = 0;

        if (!RunApp(local_python, L"", FALSE, &exitCode))
        {
            // 启动失败（RunApp 已弹窗），直接退出
            return 1;
        }

        // 200：不更新，直接重新启动（受 10 分钟 20 次限流）
        if (exitCode == 200)
        {
            if (!RestartLimiter_TryAcquire(&limiter))
            {
                MessageBoxW(
                    NULL,
                    L"Too many restarts in a short time.\n"
                    L"Up to 20 restarts per 10 minutes are allowed.",
                    L"Error",
                    MB_OK | MB_ICONERROR
                );
                break;
            }

            continue;
        }

        // 101～109 均触发更新，个位数作为脚本参数
        if (exitCode >= 101 && exitCode <= 109)
        {
            int updateArg = (int)(exitCode % 10);

            if (root[0] != L'\0')
            {
                LaunchUpdater(root, updateArg);
            }
            else
            {
                MessageBoxW(
                    NULL,
                    L"Failed to locate the application directory.",
                    L"Error",
                    MB_OK | MB_ICONERROR
                );
            }
        }

        // 其他退出码：保留原版的启动器返回行为
        break;
    }

    return 0;
}
