#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Mar  4 14:53:43 2024

@author: Jianpu

@blog:  https://blog.csdn.net/weixin_44237337?spm=1000.2115.3001.5343

@email: Xpji@hhu.edu.cn

@introduction: keep learning although slowly

"""

import matplotlib.ticker as mticker
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
import xarray as xr
import matplotlib.pyplot as plt
from netCDF4 import Dataset
import numpy as np
import cartopy.crs as crs
# from wrf import (getvar, interplevel, to_np, latlon_coords, get_cartopy,
#                  cartopy_xlim, cartopy_ylim)
import pandas as pd
import matplotlib.patches as mpatches

from sympy import symbols, exp, diff, factorial



################################################################################
###
###   numpy function 
###
################################################################################

def hermite(n, x):
    if n == 0:
        return 1
    elif n == 1:
        return 2 * x
    else:
        h0 = 1
        h1 = 2 * x
        for i in range(2, n + 1):
            hn = 2 * x * h1 - 2 * (i - 1) * h0
            h0 = h1
            h1 = hn
        return h1


def hermite_polynomial(n, y):
    """
    计算 Hermite 多项式 H_n(y) 的值
    """
    if n == 0:
        return 1
    elif n == 1:
        return 2 * y
    elif n == 2:
        return 4 * y**2 - 2
    elif n == 3:
        return 8 * y**3 - 12 * y
    elif n == 4:
        return 16 * y**4 - 48 * y**2 + 12
    elif n == 5:
        return 32 * y**5 - 160 * y**3 + 120 * y
    else:
        # 对于 n > 5 的情况，使用递归定义 Hermite 多项式
        return 2 * y * hermite_polynomial(n - 1, y) - 2 * (n - 1) * hermite_polynomial(n - 2, y)

    
y_values = np.arange(-4, 4.1, 0.1)

# 定义不同的 n 值
n_values = [0, 1, 2, 3, 4,5]
colors = ['green', 'red', 'lightgreen', 'orange', 'purple', 'darkblue']

# 绘制曲线
plt.figure(figsize=(10, 6),dpi=200)

for i, n in enumerate(n_values):
    H_values = [hermite_polynomial(n, y_val) for y_val in y_values]
    plt.plot(y_values, H_values, label=f'n={n}',linewidth=2.5,color=colors[i])
    plt.ylim(-50,50)
    plt.yticks(np.arange(-50,50,10))
plt.xlabel('y')
plt.ylabel('Hermite Polynomial')
plt.title('Hermite Polynomials for Different n')
plt.grid(True)
plt.legend()
plt.show()




################################################################################
###
###   sympy function 
###
################################################################################

from sympy import symbols, hermite_poly, plot

# Define symbols
x = symbols('x')

n_values = [0, 1, 2, 3, 4, 5]

p = plot(legend=True, show=False)

for n in n_values:
    Hn = hermite_poly(n, x)
    p.extend(plot(Hn, (x, -3, 3), line_color=colors[n], label=f'n={n}', show=False))


p.title = 'Hermite Polynomials for Different n (SymPy)'
p.xlabel = 'x'
p.ylabel = 'Hermite Polynomial'
p.ylim = (-50, 50)  # Set the y-axis range
p.yticks = range(-50, 51, 10)  # Set the y-axis ticks with an interval of 10
p[0].line_color = 'green'  # Set the color for the first plot manually
p.show()
