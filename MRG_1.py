# -*- coding: utf-8 -*-
"""
Created on Fri Oct  6 16:46:32 2023

@author: jianpu

@blog :  https://blog.csdn.net/weixin_44237337?spm=1000.2115.3001.5343

@email: 211311040008@hhu.edu.cn

introduction : keep learning althongh walk slowly
"""

import os
import matplotlib.pyplot as plt
import cartopy.feature as cfeature
from cartopy.mpl.ticker import LongitudeFormatter, LatitudeFormatter
import cartopy.crs as ccrs
import numpy as np
from matplotlib import ticker 
from matplotlib.gridspec import GridSpec
import  cmaps
from matplotlib import colors
import matplotlib.patches as mpatches
import argparse


def get_uvh(n, planetary_zonal_wavenumber):
    dekm = 111.0 
    nlon = 360
    nlat = 181
    lkm = 1390     # the order of 12.5 latitude 
    h_equ = 90      # m
    deltx = np.arange(0, 360, 1) * dekm / lkm
    delty = np.linspace(-90, 90, nlat) * dekm / lkm

    v = np.zeros((nlon, nlat))
    u = np.zeros((nlon, nlat))
    h = np.zeros((nlon, nlat))

    def hny(n, y):
        if n == 0:
            return 1.
        elif n == 1:
            return 2. * y
        elif n == 2:
            return 4. * y * y - 2.

    if n == 0:
        print('wave is MRG mode')
        g = 9.8         # m/s**2
        
        c = np.sqrt(g * h_equ)  # gravity wave speed : 44.3 m/s 
        k = planetary_zonal_wavenumber * 1390 / 6378.1
        n = 0
        am = 0.1
        omega = k / 2 - np.sqrt((k / 2) ** 2 + 1)     # non dimensional 

        for j in range(nlat):
            for i in range(nlon):
                a = np.exp(-0.5 * delty[j] ** 2)
                b = np.sin(k * deltx[i])
                v[i, j] = hny(n, delty[j]) * c * am * a * np.cos(k * deltx[i])
                u[i, j] = hny(n, delty[j]) * c * am * (delty[j] / (k - omega)) * a * b
                h[i, j] = hny(n, delty[j]) * c ** 2 * am * delty[j] / (k - omega) * a * b

    elif n == 1:
        print('wave is ER mode')
        g = 9.8         # m/s**2
       
        c = np.sqrt(g * h_equ)  # gravity wave speed : 44.3 m/s 
        k = planetary_zonal_wavenumber * 1390 / 6378.1
        am = 0.16
        n = 1
        omega = -k / (k ** 2 + (2 * n + 1))

        for j in range(nlat):
            for i in range(nlon):
                v[i, j] = am * c * hny(n, delty[j]) * np.exp(delty[j] * delty[j] / (-2.)) * np.cos(k * deltx[i])
                a = -np.exp(delty[j] * delty[j] / (-2.)) / (omega * omega - k * k)
                b = k * delty[j] * hny(n, delty[j]) - 2. * n * omega * hny(n - 1, delty[j]) + omega * delty[j] * hny(n, delty[j])
                h[i, j] = am * c * c * a * b * np.sin(k * deltx[i])
                vstar = v / c
                hstar = h / (c ** 2)
                u[i, j] = am * c * (1. / omega) * (k * hstar[i, j] - (delty[j] * vstar[i, j] * np.sin(k * deltx[i]) / np.cos(k * deltx[i])))

    elif n == -1:
        print('wave is Kelvin mode')
        g = 9.8         # m/s**2
        
        k = planetary_zonal_wavenumber * 1390 / 6378.1
        c = np.sqrt(g * h_equ)  # gravity wave speed
        omega = k * c
        am = 1  # the amplitude of the perturbation

        for j in range(nlat):
            for i in range(nlon):
                a = np.exp(-0.5 * delty[j] ** 2)
                u[i, j] = c * am * a * np.cos(k * deltx[i])
                v[i, j] = 0
                h[i, j] = c ** 2 * (omega / k) * am * a * np.cos(k * deltx[i])

    return u, v, h, k, omega, n


parser = argparse.ArgumentParser(description='Process MRG wave model parameters')
parser.add_argument('--n', type=int, default=0, help='Wave mode (0, 1, -1)')
parser.add_argument('--planetary_zonal_wavenumber', type=float, default=10, help='Planetary zonal wavenumber')
args = parser.parse_args()

n = args.n
planetary_zonal_wavenumber = args.planetary_zonal_wavenumber

u, v, h, k, omega, n = get_uvh(n, planetary_zonal_wavenumber)

mode = 'MRG' if n == 0 else 'ER' if n == 1 else 'Kelvin'





lon = np.arange(0,360,1)
lat = np.arange(-90,90.1,1)
x,y = np.meshgrid(lon,lat)
color_list = [
    '#3469B8',
    '#558CCA',
    '#83B1DD',
    '#FFFFFF',
    '#FFBCBC',
    '#FF8E8C',
    '#FF645B'
]

cmap = colors.ListedColormap(color_list)



# ### calculate divergence
# ### eq. du/dx +dv/dy


# dx,dy   = mpcalc.lat_lon_grid_deltas(lon,lat)

X, Y = np.meshgrid(lon, lat)

du = np.gradient(u.T, axis=1)
dx = np.gradient(X, axis=1)
dv = np.gradient(v.T, axis=0)
dy = np.gradient(Y, axis=0)
div = (du/dx + dv/dy)*1e1

def make_map(ax, box): 
    # 设置地图范围和投影方式
    ax.set_extent(box, crs=ccrs.PlateCarree())
    # 添加陆地特征并设置颜色
    land = cfeature.NaturalEarthFeature('physical', 'land', '50m',
                                        edgecolor='gray', facecolor='None')
    ax.add_feature(land)
    # 设置海岸线分辨率
    ax.coastlines()
    # 设置网格线样式和标签
    
    ax.set_xticks(np.arange(box[0], box[1], 30), crs=ccrs.PlateCarree())
    ax.set_yticks(np.arange(box[2], box[3], 20), crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LongitudeFormatter(zero_direction_label=False))
    ax.yaxis.set_major_formatter(LatitudeFormatter())

    ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
    # ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(n=3))
    return ax
x, y = np.meshgrid(lon, lat)
step = 5
proj = ccrs.PlateCarree(central_longitude=180)
# 创建画布和 GridSpec 布局



fig = plt.figure(figsize=(16,12), dpi=300)
gs = GridSpec(3, 1, figure=fig)
ax = plt.subplot(gs[0, 0], projection=proj)
box = [0, 200, -40, 41]
make_map(ax, box)
title1 = f'k={round(k,2)} n={n}'
title2 = f'ω={round(omega, 2)}'
ax.set_title(f'{title1} {title2}', loc='left')
ax.set_title(f'{mode}'+' mode (dim), Shaded(u),contour(v) ', loc='right')
plot = ax.contourf(lon, lat, u.T, cmap='jet', transform=ccrs.PlateCarree())
q = ax.quiver(x[::step, ::step], y[::step, ::step],
              u.T[::step, ::step], v.T[::step, ::step],
              transform=ccrs.PlateCarree())
cs = ax.contour(lon, lat, v.T, 
                levels=np.array([-4,-3,-2,-1,
                          1,2,3,4]), 
                colors='k', transform=ccrs.PlateCarree(),
                alpha=0.8)
w_, h_ = 0.12, 0.12
rect = mpatches.Rectangle((1 - w_, 0), w_, h_, transform=ax.transAxes,
                            fc='white', ec='k', lw=0.5, zorder=1.1)
ax.add_patch(rect)
qk = ax.quiverkey(q, X=1 - w_/2, Y=0.8*h_, U=1,
                  label=f'{1} m/s', labelpos='S',
                  labelsep=0.09, fontproperties={'size': 'x-small'})
# ax.clabel(cs, inline=True, fontsize=8, fmt='%.2f', colors='black', manual=False)

[txt.set_bbox(dict(facecolor='white', edgecolor='w',boxstyle='round')) if txt.get_text() in ('4.00','2.00', '-4.00','-2.00') else txt.set_visible(False) for txt in cs.labelTexts]

cbar = fig.colorbar(plot, ax=ax, shrink=0.75, pad=0.05,
                    orientation='vertical')
cbar.ax.tick_params(which='major', 
                    direction='in', 
                    length=3,
                    width=1, 
                    pad=8, 
                    labelsize=8,
                    bottom=True, left=True, right=True, top=True)

ax1 = plt.subplot(gs[1, 0], projection=proj)
make_map(ax1, box)

plot1 = ax1.pcolormesh(x, y, div, shading='nearest', cmap=plt.get_cmap('coolwarm'),
                        transform=ccrs.PlateCarree())

ax1.set_title('Shaded(conv&div),contour(geopotential)', loc='right')
ax1.quiver(x[::step, ::step], y[::step, ::step],
              u.T[::step, ::step], v.T[::step, ::step],
              transform=ccrs.PlateCarree())
ax1.contour(lon, lat, h.T, 
              levels=np.array([-40,-30,-20,-10,
                        10,20,30,40])*1,  
                colors='k', transform=ccrs.PlateCarree(),
                alpha=0.8)
cbar1 = fig.colorbar(plot1, ax=ax1, shrink=0.75, pad=0.05,
                    orientation='vertical')
cbar1.ax.tick_params(which='major', 
                    direction='in', 
                    length=3,
                    width=1, 
                    pad=8, 
                    labelsize=8,
                    bottom=True, left=True, right=True, top=True)

ax2 = plt.subplot(gs[2, 0], projection=proj)
box = [0, 200, -40, 41]
make_map(ax2, box)
title1 = f'k={round(k,2)} n={n}'
title2 = f'ω={round(omega, 2)}'
ax2.set_title(f'{title1} {title2}', loc='left')
ax2.set_title(f'{mode}'+ ' mode(non dim)', loc='right')
plot = ax2.contourf(lon, lat, u.T/44.3, cmap=cmap, transform=ccrs.PlateCarree())
q = ax2.quiver(x[::step, ::step], y[::step, ::step],
              u.T[::step, ::step]/44.3, v.T[::step, ::step]/44.3,
              transform=ccrs.PlateCarree())
w_, h_ = 0.12, 0.12
rect = mpatches.Rectangle((1 - w_, 0), w_, h_, transform=ax2.transAxes,
                            fc='white', ec='k', lw=0.5, zorder=1.1)
ax2.add_patch(rect)
qk = ax2.quiverkey(q, X=1 - w_/2, Y=0.8*h_, U=0.1,
                  label=f'{0.1} m/s', labelpos='S',
                  labelsep=0.09, fontproperties={'size': 'x-small'})
cs = ax2.contour(lon, lat, v.T/44.3, 
                levels=np.array([-6,-4,-3,-2,2,3,4,6])*0.01, 
                colors='k', transform=ccrs.PlateCarree(),
                alpha=0.8)
cbar2 = fig.colorbar(plot, ax=ax2, shrink=0.75, pad=0.05,
                    orientation='vertical')
cbar2.ax.tick_params(which='major', 
                    direction='in', 
                    length=3,
                    width=1, 
                    pad=8, 
                    labelsize=8,
                    bottom=True, left=True, right=True, top=True)

# # # # 将数组保存为.npy文件



path_out = os.path.join('./', mode + '_' + str(planetary_zonal_wavenumber))

if not os.path.exists(path_out):
    os.makedirs(path_out)
    print(f"Folder {path_out} created successfully!")
else:
    print(f"Folder {path_out} already exists.")



if not os.path.exists(path_out):
    # 如果不存在，则创建文件夹
    os.makedirs(path_out)
    print(f"文件夹 {path_out} 创建成功！")
else:
    print(f"文件夹 {path_out} 已存在。")

figsavepath = os.path.join(path_out,mode+'_1.png')

fig.savefig(figsavepath, dpi=400, bbox_inches='tight')
np.save(os.path.join(path_out,mode+'_u.npy'), u)
np.save(os.path.join(path_out,mode+'_v.npy'), v)
np.save(os.path.join(path_out,mode+'_h.npy'), h)
np.save(os.path.join(path_out,mode+'_lat.npy'), lat)
np.save(os.path.join(path_out,mode+'_lon.npy'), lon)






print('non dimensional k ==',k)
print('non dimensional omega ==',omega)



















