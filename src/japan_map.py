import geopandas as gpd
import matplotlib.pyplot as plt

filename = "resources/N03-200101_GML/N03-20_200101.shp"
japan = gpd.read_file(filename, encoding="cp932")
japan.plot(edgecolor='gray', facecolor='none')
# グラフのタイトルを設定する
plt.title('Japan Map')

# 軸を非表示にする
plt.axis('off')

# 地図を表示する
plt.show()
