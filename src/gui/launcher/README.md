# WWA Launcher

### ico

https://www.icoconverter.com/

![logo](../resource/images/logo.ico)

### compiling

x64 Native Tools Command Prompt for VS 2022

```cmd
rc wwa.rc

cl /utf-8 wwa.c wwa.res /Fe:WWA.exe /link /SUBSYSTEM:CONSOLE /MANIFEST:EMBED /MANIFESTUAC:"level='requireAdministrator' uiAccess='false'"
```


