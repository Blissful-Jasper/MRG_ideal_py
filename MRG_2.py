# -*- coding: utf-8 -*-
"""
Created on Fri Oct  6 22:07:30 2023

@author: jianpu

@blog :  https://blog.csdn.net/weixin_44237337?spm=1000.2115.3001.5343

@email: 211311040008@hhu.edu.cn

introduction : keep learning althongh walk slowly
"""
import matplotlib.pyplot as plt
import cartopy.feature as cfeature
from cartopy.mpl.ticker import LongitudeFormatter, LatitudeFormatter
import cartopy.crs as ccrs
import numpy as np
from matplotlib import ticker 
import os
import argparse
from matplotlib import colors
nlon = 360   # number longitude  
nlat = 181   # number latitude
nlev = 26    # number Vertical levels
c = 44.3     # wave velocity

dekm = 111.0 # 1 degree = 110 kilometers, an approximation
lkm = 1390   # Rossby Deformation Radius
hs = 7.7     # Scale Height (km)
pi = 3.14159 # pi
h = 90      # Height(m)
r = 287.05   # Gas constant of dry air( J/(kg*K))
dtdz = -6.0  # Average lapse rate(K*km-1)
g = 9.81     # Gravity acceleration(m/s2)
cpd = 1.00407 # Specific heat for dry air( KJ/(kg*K) )

# Calculate function G(z), expression (18)
n2 = r / hs * (dtdz + g / cpd) # expression(20)
m = np.sqrt(n2 / (g * h) - 1. / (4. * hs * hs)) # expression(19)
l = 2 * pi / m
cs = np.sqrt(g * h)


lev = np.zeros(nlev)
gz = np.zeros(nlev)

# Some initialization
lon = np.arange(0,360, 1)
lat = np.linspace(-90, 90, nlat)
u2d = np.zeros((nlon, nlat))
v2d = np.zeros((nlon, nlat))
h2d = np.zeros((nlon, nlat))
u3d = np.zeros((nlon, nlat, nlev))
v3d = np.zeros((nlon, nlat, nlev))
h3d = np.zeros((nlon, nlat, nlev))

deltx = np.arange(0,360, 1) * dekm / lkm
delty = np.linspace(-90, 90, nlat) * dekm / lkm

# Get Vertical Levels. Unit: km
lev = np.array([0.132, 0.583, 1.054, 1.547, 2.063, 2.609, 3.182, 3.792,
                4.442, 5.138, 5.888, 6.703, 7.595, 8.581, 9.682, 10.935,
                12.396, 13.236, 14.177, 15.260, 16.568, 17.883, 19.620,
                20.743, 22.139, 23.971])

# Read u2d, v2d, h2d from files


parser = argparse.ArgumentParser(description='Process MRG wave model parameters')
parser.add_argument('--n', type=int, default=0, help='Wave mode (0, 1, -1)')
parser.add_argument('--planetary_zonal_wavenumber', type=float, default=10, help='Planetary zonal wavenumber')
args = parser.parse_args()

n = args.n
planetary_zonal_wavenumber = args.planetary_zonal_wavenumber

# Example usage:
def read_variables(n, planetary_zonal_wavenumber=None):
    mode = 'MRG' if n == 0 else 'ER' if n == 1 else 'Kelvin'
    
    if n == -1:
        k = planetary_zonal_wavenumber * 1390 / 6378.1          # k=aL/Re
        am = 0.1          # amplitude of the perturbation
    elif n == 0:
        k = planetary_zonal_wavenumber * 1390 / 6378.1               # k=aL/Re
        am = 0.1        # amplitude of the perturbation
    elif n == 1:
        k = planetary_zonal_wavenumber * 1390 / 6378.1          # k=aL/Re
        am = 0.1        # amplitude of the perturbation
        
    path_input = os.path.join('./', mode + '_' + str(planetary_zonal_wavenumber))

    u_file = os.path.join(path_input, f'{mode}_u.npy')
    v_file = os.path.join(path_input, f'{mode}_v.npy')
    h_file = os.path.join(path_input, f'{mode}_h.npy')

    u2d = np.load(u_file)
    v2d = np.load(v_file)
    h2d = np.load(h_file)

    return u2d, v2d, h2d, k, mode

u2d, v2d, h2d, k, mode = read_variables(n, planetary_zonal_wavenumber)



print("Lz =", l, ", Cs =", cs)

for z in range(nlev):
    print(z)
    if lev[z] >= 18.0:
        gz[z] = 0.
    else:
        gz[z] = np.exp(lev[z] / (2 * hs)) * np.cos(-m * lev[z]) # expression(18)
    print("G(", z, ") =", gz[z])
    
# 定义横轴取值范围和纵轴数据

fig, ax = plt.subplots(dpi=200,figsize=(6,6))
fig.canvas.draw()
ax.plot(gz,np.linspace(-3,2,26),'k')
ax.set_yticks([ -3,-2, -1, 0, 1,2])
ax.set_yticklabels(['0', '5', '10', '15', '20','25'])
ax.set_xticks([-3, -2, -1, 0, 1,2])
ax.set_xticklabels(['-3', '-2', '-1', '0', '1','2'])
ax.set_ylim(-3,2)
ax.set_xlabel('G')
ax.set_ylabel('Height(km)')

# plt.gca().set_aspect('equal')

# Construct 3-D Field

for z in range(nlev):
    
    """
    z from 0,1,2,3,4,,,,,25

    """
    
    print(z)

            
    u3d[:, :, z] = u2d * gz[z]   # expression(15)
    v3d[:, :, z] = v2d * gz[z]   # expression(17)
    h3d[:, :, z] = h2d * gz[z]   # expression(16)

# Output to files

path_out = os.path.join('./', mode + '_' + str(planetary_zonal_wavenumber))

np.save(os.path.join(path_out,mode+'_u3d.npy'), u3d)
np.save(os.path.join(path_out,mode+'_v3d.npy'), v3d)
np.save(os.path.join(path_out,mode+'_h3d.npy'), h3d)
np.save(os.path.join(path_out,mode+'_lat3d.npy'), lat)
np.save(os.path.join(path_out,mode+'_lon3d.npy'), lon)



np.sum(np.isnan(lat))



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
print('save succed',mode)
def make_map(ax, title,box): 
    # 设置地图范围和投影方式
    # ax.set_extent(box, crs=ccrs.PlateCarree())
    # 添加陆地特征并设置颜色
    land = cfeature.NaturalEarthFeature('physical', 'land', '50m',
                                        edgecolor='gray', facecolor='None')
    ax.add_feature(land)
    # 设置海岸线分辨率
    ax.coastlines()
    # 设置网格线样式和标签
    ax.set_xticks(np.arange(box[0], box[1], 40), crs=ccrs.PlateCarree())
    ax.set_yticks(np.arange(box[2], box[3], 20), crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LongitudeFormatter(zero_direction_label=False))
    ax.yaxis.set_major_formatter(LatitudeFormatter())

    ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
    ax.set_title(title)

    return ax
x, y = np.meshgrid(lon, lat)

fig, axs = plt.subplots(nrows=5, ncols=2, figsize=(8, 12),
              dpi=200, subplot_kw={'projection': ccrs.PlateCarree(0)})
titles = ['Altitude: ' + str(val) + ' level' for val in lev]
box = [0, 160, -40, 41]
cbposition_gpm = fig.add_axes([0.19, 0.25, 0.66, 0.01])
# 遍历所有子图并画出 u3d 对应高度层的数据
for i, ax in enumerate(axs.flat):
    if i < 9:
        step = 3
        make_map(ax,titles[i],box)
        plot = ax.contourf(lon, lat, u3d[:,:,i].T, 
                           # borm=divnorm,
                           extend='both',
                           levels=np.linspace(-0.8,0.8,11),
                           cmap=cmap,
                           transform=ccrs.PlateCarree())
        cs = ax.contour(lon, lat, v3d[:,:,i*3].T,
                    levels=[-4,-3,-2,-1,
                              1,2,3,4], 
                    colors='k', transform=ccrs.PlateCarree(),
                    alpha=0.8)
        q = ax.quiver(x[::step, ::step], y[::step, ::step],
                  u3d[:,:,i*3].T[::step, ::step], 
                  v3d[:,:,i*3].T[::step, ::step],
                  transform=ccrs.PlateCarree())
        ax.set_extent(box, crs=ccrs.PlateCarree())

# 调整子图间距
fig.delaxes(axs.flatten()[-1])
fig.delaxes(axs.flatten()[-2])
plt.subplots_adjust(hspace=0.4)
fig.colorbar(plot,cax=cbposition_gpm,orientation='horizontal',label='zonal wind (m/s)')
fig.savefig('./MRG_2.png', dpi=400, bbox_inches='tight')
# 显示图像
plt.show()
