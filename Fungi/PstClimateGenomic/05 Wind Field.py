# Task: ERA5 wind-field extraction and plotting
# Input: monthly ERA5 NetCDF file and a regional shapefile
# Output: wind-field figure
# Run: python 05_wind_field.py; set env WIND_NC, REGION_SHP, WIND_OUT

'''
import cdsapi

c = cdsapi.Client()

c.retrieve(
    'reanalysis-era5-pressure-levels-monthly-means',
    {
        'format': 'netcdf',
        'product_type': 'monthly_averaged_reanalysis',
        'variable': [
            'u_component_of_wind', 'v_component_of_wind',
        ],
        'pressure_level': '700',
        'year': '2024',
        'month': [
            '04', '05', '06',
            '07',
        ],
        'time': '00:00',
        'area': [
            44, 88, 30,
            110,
        ],
    },
    os.environ.get('WIND_NC', 'era5_wind.nc'))
'''

import os
import matplotlib.pyplot as plt
import cv2
import geopandas as gp
import scipy
import xarray as xr  # read NetCDF file
import numpy as np
np.seterr(divide='ignore',invalid='ignore')
import geopandas as gp
import scipy
import cartopy.crs as ccrs   # map projection
import cartopy.feature as cfeat  # read shapefile
from cartopy.io.shapereader import Reader  # read a user-supplied shapefile
from cartopy.mpl.ticker import LongitudeFormatter,LatitudeFormatter  # format axes as longitude/latitude
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER,LATITUDE_FORMATTER
import netCDF4
from netCDF4 import Dataset
from matplotlib import pyplot
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)
ds = Dataset(os.environ.get('WIND_NC', 'era5_wind.nc'))
print(ds.variables.keys())
for var in ds.variables.keys():
    data=ds.variables[var][:].data
    print(var,data.shape)
long= ds.variables['longitude'][:]
lati= ds.variables['latitude'][:]
time=ds.variables['time'][:]
u10=ds.variables['u'][:]
v10=ds.variables['v'][:]
print(long[0],long[-1],lati[0],lati[-1])
print(long.shape,lati.shape)
lon2d, lat2d = np.meshgrid(long, lati)
u10_aim=np.mean(u10[1:361,:,:],axis=0)
v10_aim=np.mean(v10[1:721,:,:],axis=0)
proj = ccrs.PlateCarree(central_longitude=180)
fig = plt.figure(figsize=(10,8),dpi=550)  # create figure
ax = fig.subplots(1, 1, subplot_kw={'projection': proj})  # create axes
u_all=u10_aim
v_all=v10_aim
ws=np.sqrt(u_all*u_all+v_all*v_all)
provinces = cfeat.ShapelyFeature(
    Reader(os.environ.get('REGION_SHP', 'region.shp')).geometries(),
    proj,edgecolor='k',
    facecolor='none'
)
ax.add_feature(provinces,linewidth=0.6,zorder=1)
extent=[88,110,30,44]## longitude-latitude extent
dlon, dlat = 2.5, 2   # grid spacing
xticks = np.arange(88, 110, dlon)  # define plotting range
#ax.xaxis.set_major_formatter(LONGITUDE_FORMATTER)  # add degree symbols to the axes
yticks = np.arange(30, 44, dlat)
#ax.yaxis.set_major_formatter(LatitudeFormatter())
ax.set_extent(extent)     # display the selected region
plt.xticks(xticks,fontproperties = 'Times New Roman',fontsize=12,fontweight='bold')
plt.yticks(yticks,fontproperties = 'Times New Roman',fontsize=12,fontweight='bold')
plt.xlim((88,110))
plt.ylim(30,44)
'''
cq =plt.streamplot(lon2d[::4,::4],lat2d[::4,::4],u_all[::4,::4],v_all[::4,::4],color='b',density = 1,zorder=1)


q = ax.quiver(lon2d[::2,::2],lat2d[::2,::2],u_all[::2,::2],v_all[::2,::2],ws[::2,::2],transform=ccrs.PlateCarree(),scale=150,color='b',width=0.002,headwidth=3,headlength=4.5,cmap=plt.cm.jet)
ax.quiverkey(q, 0.95, 1.05, 10, '3 m/s', labelpos='S',coordinates='axes')# wind-speed scale bar
ax.set_title(' ')
plt.show()

cq =ax.quiver(lon2d[::2,::2],lat2d[::2,::2],u_all[::2,::2],v_all[::2,::2],color='b',scale=150,zorder=1,width=0.002,headwidth=3,headlength=4.5)
'''
cq =ax.quiver(lon2d[::2,::2],lat2d[::2,::2],u_all[::2,::2],v_all[::2,::2],ws[::2,::2],cmap=plt.cm.jet,scale=150,zorder=1,width=0.002,headwidth=3,headlength=4.5)
ax.quiverkey(cq, 0.95, 1.05, 3, '3 m/s', labelpos='S',coordinates='axes')# wind-speed scale bar
#ax.set_title('2022.4-7')

plt.savefig(os.environ.get('WIND_OUT', 'wind_field.jpg'),dpi=500)
