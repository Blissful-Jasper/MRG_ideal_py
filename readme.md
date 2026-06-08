# MRG_py_ideal README

## 项目概述

这个目录是一套用于构造理想化赤道波初始场的 Python 工作目录，核心目标是生成可供 WRF/WPS 使用的 **MRG / ER / Kelvin** 波扰动场，并最终输出为 `pywinter` 的中间格式文件 `FILE:2021-01-01_00`。

这套流程主要分为三步：

1. `MRG_1.py`
   - 生成二维水平扰动场 `u / v / h`
   - 输出二维数组和诊断图
2. `MRG_2.py`
   - 用垂直结构函数把二维扰动扩展成 26 层三维场
   - 输出 `u3d / v3d / h3d`
3. `MRG_3.py`
   - 将三维波场与平均探空、土壤和地表信息拼接
   - 通过 `pywinter` 写出 `FILE:2021-01-01_00`

此外，目录中还保留了：

- 已经生成好的实验结果目录，如 `MRG_10.0/`
- Kelvin 波结果目录 `kelvin/`
- 一组更高等效深度实验结果 `hgh_200_m/`
- 一份历史脚本备份 `backup_code/`
- 一个 Hermite 多项式辅助脚本 `cal_hermite.py`

需要注意的是，在第三个MRG_3.py脚本中，需要用到一个额外的安装包用来生成WRF模式中，在WPS中需要输入的FILE文件，该安装包安装比较复杂。GitHub路径为：https://github.com/dniloash/Pywinter
虽然该路径下提供了以下两种安装方案：

```

pip install pywinter

or

pip install git+https://github.com/dniloash/Pywinter
```

但是在自己本机上可能无法顺利安装，因为它需要fortran compile（gfortran)

建议在小服务器上新建一个python环境进行尝试安装，这里提供一种解决思路，将GitHub上的源文件下载下来，直接导入到你个人的python环境中进行调用。或者将主要用到的函数命令打包到自己的环境目录下进行使用。或者，更简单的方法，使用我已经安装完成的环境，复制一份到自己的路径下：

- `/Users/xpji/.conda/envs/py310/bin/python3`

### 如何运行相关脚本以及注意点

在相关python环境准备完成的情况，运行相关脚本，第一个和第二个脚本比较容易实现：

#### 第一个脚本MRG_1.py ，生成水平波动结构

```python MRG_1.py ```

输出以下日志信息,说明运行成功：

```python
wave is MRG mode
Folder ./MRG_10 created successfully!
文件夹 ./MRG_10 已存在。
non dimensional k == 2.179332403066744
non dimensional omega == -0.38931061733978645
```

![image-20260410112842038](/Users/lipu/Library/Application Support/typora-user-images/image-20260410112842038.png)

 #### 第2个脚本MRG_2.py ，通过扩线生成3维波动结构

```python MRG_2.py ```

```
Lz = 15.960510505922333 , Cs = 29.71363323459452
0
G( 0 ) = 1.0072467983483
1
G( 1 ) = 1.0113491621619404
2
G( 2 ) = 0.9799722082109696
3
G( 3 ) = 0.9068908527664044
4
G( 4 ) = 0.7865612485933888
5
G( 5 ) = 0.6128175442302934
6
G( 6 ) = 0.3845909736218503
7
G( 7 ) = 0.09967417937898873
8
G( 8 ) = -0.23611357985825995
9
G( 9 ) = -0.6095919991648316
10
G( 10 ) = -0.9960057710015051
11
G( 11 ) = -1.354090012287287
12
G( 12 ) = -1.6187206737739595
...
```

#### 第三个脚本MRG_3.py，生成WPS-前置文件

运行第三个脚本，生成FILE文件，需要注意两点：

- 确保拥有垂直廓线的数据，调整垂直廓线的路径，可以复制到自己的路径下，当前我的存放路径为：

  `fi = '/Users/xpji/work_for_myself/MRG_wave_model/MRG_py_code/Mean_Sounding-hurricane.csv'`

- 确保自己的路径存在一份skin_temper.nc 以及一份soil.nc, 文件从ERA5官网下载，只是用来在创建FILE文件中填入相关信息，因为WRF-WPS中运行需要这两个变量，可以查看：https://www2.mmm.ucar.edu/wrf/users/wrf_users_guide/build/html/wps.html#required-input-for-running-wrf。
- 可能不够完美，是否需要自己创建有待进一步思考。
  - 我已经提前下载好两个文件，分别存储在
  - `'/Users/xpji/code/soil_data_for_ideal_model/download_skin_temp.nc'`以及`"/Users/xpji/code/soil_data_for_ideal_model/download.nc"`,可以从我那里拷贝到自己的路径下
- 运行第三个脚本，应该生成`FILE:2021-01-01_00`文件，用来驱动WRF-WPS

----



以下内容由GPT生成，方便理解相关数据说明

---

## 目录结构

```text
MRG_py_ideal/
├── MRG_1.py
├── MRG_2.py
├── MRG_3.py
├── run.sh
├── cal_hermite.py
├── FILE:2021-01-01_00
├── MRG_10.0/
├── kelvin/
├── hgh_200_m/
│   ├── code_1.py
│   ├── MRG_2.0/
│   ├── MRG_5.0/
│   ├── MRG_6.0/
│   ├── MRG_10.0_hgh_200m/
│   ├── MRG_15.0/
│   ├── MRG_20.0/
│   └── MR_backup/
├── backup_code/
└── readme.md
```

---

## 主流程说明

### 1. `MRG_1.py`

**功能**

- 根据解析赤道波理论，生成二维水平场：
  - `u`：纬向风
  - `v`：经向风
  - `h`：位势高度相关扰动
- 支持三种模式：
  - `n = 0`：MRG
  - `n = 1`：ER
  - `n = -1`：Kelvin
- 支持通过 `planetary_zonal_wavenumber` 指定行星尺度纬向波数
- 同时绘制 3 张诊断图：
  - `u/v` 风场图
  - 散度与位势图
  - 无量纲归一化图

**输入参数**

通过命令行传入：

```bash
python MRG_1.py --n 0 --planetary_zonal_wavenumber 10
```

参数含义：

- `--n`
  - `0` = MRG
  - `1` = ER
  - `-1` = Kelvin
- `--planetary_zonal_wavenumber`
  - 行星尺度纬向波数，默认 `10`

**输出内容**

脚本会尝试写到：

```text
/Users/xpji/work_for_myself/MRG_wave_model/MRG_py_ideal/<mode>_<wavenumber>/
```

例如：

- `MRG_10.0/`

输出文件包括：

- `<mode>_1.png`
- `<mode>_u.npy`
- `<mode>_v.npy`
- `<mode>_h.npy`
- `<mode>_lat.npy`
- `<mode>_lon.npy`

**网格信息**

- 水平网格：`360 x 181`
- 经度范围：`0 ~ 359`
- 纬度范围：`-90 ~ 90`

**备注**

- 脚本导入了 `cmaps`，但当前目录中没有这个模块文件
- 当前脚本中 `cmaps` 实际没有被核心逻辑使用，但如果你的环境没有这个包，脚本仍然会在导入阶段报错

---

### 2. `MRG_2.py`

**功能**

- 读取 `MRG_1.py` 生成的二维场
- 计算垂直结构函数 `G(z)`
- 将二维扰动扩展为 26 层三维场

**主要物理设定**

- 垂直层数：`26`
- 水平网格：`360 x 181`
- 等效深度：`h = 90 m`
- 比热、重力、尺度高度等参数在脚本中写死

**输入**

从目录：

```text
/Users/xpji/work_for_myself/MRG_wave_model/MRG_py_ideal/<mode>_<wavenumber>/
```

读取：

- `<mode>_u.npy`
- `<mode>_v.npy`
- `<mode>_h.npy`

**输出**

写回同一目录：

- `<mode>_u3d.npy`
- `<mode>_v3d.npy`
- `<mode>_h3d.npy`
- `<mode>_lat3d.npy`
- `<mode>_lon3d.npy`

**运行方式**

```bash
python MRG_2.py --n 0 --planetary_zonal_wavenumber 10
```

---

### 3. `MRG_3.py`

**功能**

- 读取三维波动场和二维地面场
- 结合平均探空资料恢复：
  - 三维温度 `TT`
  - 三维相对湿度 `RH`
  - 三维位势高度 `GHT`
  - 2 米温度、10 米风、地面气压、海平面气压
- 进一步读取外部土壤温度、土壤湿度、地表温度等资料
- 使用 `pywinter` 写出 WRF/WPS 可用的中间文件：
  - `FILE:2021-01-01_00`

**输入**

来自 `<mode>_<wavenumber>/` 目录：

- `<mode>_u3d.npy`
- `<mode>_v3d.npy`
- `<mode>_h3d.npy`
- `<mode>_u.npy`
- `<mode>_v.npy`
- `<mode>_h.npy`

此外还依赖若干外部文件：

- `/Users/xpji/work_for_myself/MRG_wave_model/MRG_py_code/Mean_Sounding-hurricane.csv`
- `/Users/xpji/code/soil_data_for_ideal_model/download_skin_temp.nc`
- `/Users/xpji/code/soil_data_for_ideal_model/download.nc`

**输出**

写入 `<mode>_<wavenumber>/`：

- `FILE:2021-01-01_00`
- `<mode>_3.png`

**运行方式**

```bash
python MRG_3.py --n 0 --planetary_zonal_wavenumber 10
```

**注意**

- 这个脚本不是自包含的
- 如果外部探空、土壤、皮温文件不存在，脚本无法直接运行
- 它非常依赖作者原始机器上的绝对路径

---

## `run.sh`

`run.sh` 是这三个脚本的串行入口。

用法：

```bash
bash run.sh <n> <wavenumber>
```

例如：

```bash
bash run.sh 0 10
```

逻辑是：

1. 先运行 `MRG_1.py`
2. 如果成功，再运行 `MRG_2.py`
3. 最后运行 `MRG_3.py`

**注意事项**

- `run.sh` 里写死了 Python 解释器路径：

```text
/Users/xpji/.conda/envs/py310/bin/python3
```

- 在当前机器上如果没有这个环境，脚本不能直接使用

---

## 结果目录说明

### `MRG_10.0/`

这是当前目录下最完整的一组 MRG 结果样本，对应：

- 模式：`MRG`
- 波数：`10.0`

包含：

- `MRG_u.npy`, `MRG_v.npy`, `MRG_h.npy`
- `MRG_u3d.npy`, `MRG_v3d.npy`, `MRG_h3d.npy`
- `MRG_lat.npy`, `MRG_lon.npy`
- `MRG_lat3d.npy`, `MRG_lon3d.npy`
- `MRG_1.png`
- `MRG_3.png`
- `FILE:2021-01-01_00`

数据尺寸：

- 二维场：`(360, 181)`
- 三维场：`(360, 181, 26)`

典型数值范围：

- `MRG_u.npy`：约 `-0.70 ~ 0.70 m/s`
- `MRG_v.npy`：约 `-2.97 ~ 2.97 m/s`
- `MRG_h.npy`：约 `-20.8 ~ 20.8`

---

### `kelvin/`

保存 Kelvin 波结果。

包含：

- `kelvin_u.npy`, `kelvin_v.npy`, `kelvin_h.npy`
- `kelvin_u3d.npy`, `kelvin_v3d.npy`, `kelvin_h3d.npy`
- `kelvin_lat.npy`, `kelvin_lon.npy`
- `kelvin_lat3d.npy`, `kelvin_lon3d.npy`
- `FILE:2021-01-01_00`

从数据可见：

- `kelvin_v.npy` 全部为 `0`
- 这与 Kelvin 波理论特征一致

当前目录下没有看到 Kelvin 对应的 `kelvin_1.png` 或 `kelvin_3.png`，说明这一组结果可能来自较早版本流程或后续手工整理。

---

### `hgh_200_m/`

这个目录保存了一组 **等效深度更高** 的实验结果。

子目录包括：

- `MRG_2.0/`
- `MRG_5.0/`
- `MRG_6.0/`
- `MRG_10.0_hgh_200m/`
- `MRG_15.0/`
- `MRG_20.0/`
- `MR_backup/`

它们的文件结构和 `MRG_10.0/` 类似，说明是同类型实验的不同波数或不同参数组合结果归档。

其中 `MRG_10.0_hgh_200m/` 的量级明显比根目录 `MRG_10.0/` 更大，例如：

- `MRG_u.npy`：约 `-1.04 ~ 1.04`
- `MRG_v.npy`：约 `-4.43 ~ 4.43`
- `MRG_h.npy`：约 `-46.2 ~ 46.2`

这与更大等效深度带来更大相速/更大场强的直觉是一致的。

**注意**

- 当前 `hgh_200_m/code_1.py` 更像是一个试验性脚本
- 它并不能直接准确重建 `hgh_200_m/` 下所有现有结果目录
- 因此更适合把 `hgh_200_m/` 看成“历史试验归档”

---

### `backup_code/`

这里保存了一份旧版的：

- `MRG_1.py`
- `MRG_2.py`
- `MRG_3.py`

与当前主目录脚本相比，它们是历史备份，不建议作为主要入口使用。

---

## 辅助脚本

### `cal_hermite.py`

这个脚本和主流程无直接文件依赖，作用是：

- 计算并绘制不同阶数的 Hermite 多项式
- 同时给出 `numpy` 版本和 `sympy` 版本的绘图

它的用途更像是：

- 理论验证
- 波函数结构辅助分析
- 绘图展示

如果你在研究赤道波的理论基函数，这个脚本是有帮助的；但它不是主生产流程的一部分。

---

## 依赖环境

从代码导入情况看，运行这套脚本至少需要：

- `numpy`
- `matplotlib`
- `cartopy`
- `pandas`
- `xarray`
- `netCDF4`
- `pywinter`
- `sympy`

另外还涉及一个未随仓库提供的依赖：

- `cmaps`

当前目录中没有：

- `cmaps.py`
- `Mean_Sounding-hurricane.csv`
- `download_skin_temp.nc`
- `download.nc`

所以如果只拿当前目录单独运行，`MRG_3.py` 以及部分脚本会因为依赖缺失而失败。

---

## 当前代码的主要限制

### 1. 硬编码绝对路径较多

例如：

- `/Users/xpji/work_for_myself/MRG_wave_model/MRG_py_ideal/`
- `/Users/xpji/work_for_myself/MRG_wave_model/MRG_py_code/Mean_Sounding-hurricane.csv`
- `/Users/xpji/code/soil_data_for_ideal_model/download_skin_temp.nc`
- `/Users/xpji/code/soil_data_for_ideal_model/download.nc`
- `/Users/xpji/.conda/envs/py310/bin/python3`

这意味着这套代码最初是在作者自己的机器上开发和运行的，直接迁移到别的机器上需要改路径。

### 2. 目录中的结果文件与当前脚本不一定一一对应

例如：

- 根目录有 `kelvin/`
- 但当前主脚本的输出命名更倾向于 `Kelvin_<wavenumber>/`

说明目录里包含了不同阶段生成的结果，存在命名风格混用。

### 3. `FILE:2021-01-01_00` 是二进制中间文件

系统 `file` 命令会把它误判成别的二进制格式，但根据 `MRG_3.py` 的写法，这个文件实际是：

- `pywinter` 生成的 WRF/WPS 中间格式文件

不要按普通文本文件打开它。

---

## 推荐使用方式

如果你的目标是“理解这套项目”：

1. 先看 `MRG_1.py`
2. 再看 `MRG_2.py`
3. 最后看 `MRG_3.py`
4. 再对照 `MRG_10.0/` 中的现成结果理解输出结构

如果你的目标是“把它改成可复现实验工程”，建议优先做这几件事：

1. 把所有绝对路径改成相对路径或命令行参数
2. 把缺失的外部数据文件单独整理到 `data/` 目录
3. 增加一个真正可用的环境说明
4. 把 `run.sh` 改成依赖当前环境的 `python`
5. 明确区分“主流程结果”和“历史备份结果”

---

## 一句话总结

这不是一个纯净的“发布版项目”，而是一套已经做过多轮试验的 **理想化赤道波场生成工作目录**。  
主线很清楚：`MRG_1.py -> MRG_2.py -> MRG_3.py`，但当前代码仍然强依赖作者本机路径和外部资料文件，因此更适合先作为研究归档阅读，再逐步整理成可复现工程。
