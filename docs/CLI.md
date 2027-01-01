# 命令行

**所有命令都需要以管理员身份执行**  
**所有命令都需要以管理员身份执行**  
**所有命令都需要以管理员身份执行**  

### 查看帮助文档
```cmd
.\WWA.exe -h
```

### 查看任务列表，可以获得任务的id
```cmd
.\WWA.exe list
```

### 运行任务
以每日任务为例  
```cmd
.\WWA.exe run DailyTask
```
运行中的任务可点击 **ctrl+c** 停止  
有多个账号时，可以指定配置文件，配置文件位于脚本目录内：temp/config/param-config.json  
可在页面上逐个配好复制一份，不要手动修改，若改出问题，请直接删除配置文件  
```cmd
.\WWA.exe run DailyTask -c "D:/config-id1001.json"
```

### 更多运行参数可以查看运行帮助文档
```cmd
.\WWA.exe run -h
```

### 查看软件版本号
```cmd
.\WWA.exe -v
```
