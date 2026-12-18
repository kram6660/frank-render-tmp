# 续接时钟 / 确定性约定（星宿 v2，给 D 路和工程代码用）
- 所有随机（速度线、粒子、星点、雨雪、闪烁）一律 `rng(globalFrame, layerId, i)`：种子 = 全局帧号（composition 帧，不是 Sequence 内局部帧）+ 层 id + 元素序号；禁止 Math.random、禁止用 chunk 内帧号。
- 粒子位置用「解析式」：pos = f(globalFrame/fps)（初始位置 hash(i) + 速度×t，取模回卷），不累加状态 → 任意帧可独立渲，分块渲染无接缝。
- 续接时钟 CONT：shots 里相邻镜标同一 `cont` 键时，后镜的动画时钟 = 前镜起点算起（t = globalFrame - contStart），人物动作/走路循环/飘带/背景视差跨切点不复位。
- 镜头 transform（x/y/zoom/rotate）不取整、不 toFixed，直接给浮点；ease 统一用同一组函数。
- 检查：stutter.py（重复帧/倒退/切点回溯/分块接缝）作为 qa 门的一部分，chunk 边界按 xs-render 的 chunk 参数传入。
