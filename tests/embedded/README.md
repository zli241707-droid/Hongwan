# 本地单人流程测试

使用 JDK 17、Python 3.9+、Forge 1.20.1-47.4.29 的 `libraries` 目录，以及项目编译输出。库目录需包含安装流程生成的 1.20.1 SRG 与 extra 两个归档。所有运行均在 `build/embedded` 下的独立临时目录进行，测试世界会自动清理。`--keep` 可留下副本供排错。无需网络服务、账号或图形界面。

```sh
export JAVA_HOME=/path/to/jdk17
export HW_MC_LIBRARIES=/path/to/forge/libraries
python3 tests/embedded/run.py --smoke
python3 tests/embedded/run.py --classes build/share/classes --template build/share/template
```

- 加 `--smoke` 时，检查真实方块修改、玩家选择器、世界 tick 和玩家数据保存及读取，跳过 `tests/Probe.java`。不加此参数会调用 `cn.hongwan.Probe.run(Embedded)`。
- 加 `--template` 时，先复制指定存档，在副本上通过 `LevelStorageSource` 与 `WorldLoader` 解码 `level.dat`，把解码结果与维度注册表传进 `GameTestServer`。解析失败会报错，禁止静默回退。无此参数时，使用原版游戏测试工厂生成的临时平坦世界。存在 `resources.zip` 时还会解析其物品模型 JSON。
- `--commands 文件` 逐行调用原版 Brigadier 解析器，`--execute 文件` 在测试世界中逐条执行。命令无需首部斜杠。被条件拦截或同一方块原地替换的命令也可能返回零，日志保留前 19 个零结果。`--paths 文件` 读取 `键|x|z|名称` 格式的点位，使用原版方块碰撞体检查从 dorm 开始的四方向步行连通性。该检查覆盖水平通行及薄地毯，不尝试跳跃、开门或潜行。
- `e.reloadPlayer()` 将原版玩家 NBT 写入磁盘，移除实体，创建同 UUID 的新测试玩家并读回。仅玩家数据重新加载，世界常驻。测试玩家无套接字，网络发送在本地被丢弃。

`run.py` 使用未打 Forge 补丁的真实 SRG 游戏字节码和原版数据，手动调用项目逻辑。流程自动化允许直达任务点并加速计时，不得用耗时估算真人首通时间。

## Forge 事件与跨进程读档

另有独立测试直接加载构建出的模组 JAR，使用 Forge 的 `BusBuilder` 创建本地事件总线并注册 `Hongwan.class`。手动派发真实的 `ServerTickEvent` 和 `ServerStoppingEvent`，由 `@SubscribeEvent` 订阅方法接收。

```sh
python3 tests/embedded/events.py --jar build/share/Hongwan-0.1.0-share.jar --template build/share/template
```

1. 在无 `hongwan.story` 标记的临时副本中核对方块、玩家标签、物品栏、游戏规则与界面状态。
2. 在有标记的副本中生成地图，亲历序章到聊天记录检查点，重新加载测试玩家，验证停服事件会清理界面和待处理输入。
3. 关闭测试世界和 JVM，再用新 JVM 打开刚才的临时世界。用上一次运行生成的测试 UUID 载入玩家，检查生成标记、手机和聊天记录检查点。

两种测试均未启动 Forge ModLauncher 自动发现、账号认证、联网多人服务器、图形界面或音频设备。
