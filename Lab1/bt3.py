
from pandas import read_csv
from matplotlib import pyplot
from pandas.plotting import autocorrelation_plot

# 1. Đọc dữ liệu theo tháng
series = read_csv('AirPassengers.csv', header=0, index_col=0, parse_dates=True).squeeze('columns')
print(series.head())

# 2. Phân rã: Observed = Trend x Seasonal x Residual (classical decomposition)
trend = series.rolling(12).mean().rolling(2).mean().shift(-6)
ratio = series / trend
month_avg = ratio.groupby(ratio.index.month).mean()
month_avg = month_avg / month_avg.mean()
seasonal = series.copy(deep=True).astype(float)
seasonal[:] = month_avg.loc[series.index.month].values
residual = series / trend / seasonal

# 3. Vẽ 4 thành phần
pyplot.figure(figsize=(10, 8))
parts = [('Observed', series), ('Trend', trend), ('Seasonal', seasonal), ('Residual', residual)]
for i, (name, data) in enumerate(parts):
    pyplot.subplot(4, 1, i + 1)
    pyplot.plot(data)
    pyplot.title(name)
pyplot.tight_layout()
pyplot.savefig('hinh1_decomposition.png')

# 4. Số liệu để mô tả
print('Trend đầu:', round(trend.dropna().iloc[0]), '- Trend cuối:', round(trend.dropna().iloc[-1]))
print('Hệ số mùa vụ theo tháng:')
print(month_avg.round(2))
print('Residual mean:', round(residual.mean(), 3), '- std:', round(residual.std(), 3))
print('Tự tương quan lag 1 của residual:', round(residual.dropna().autocorr(1), 2))

# Kiểm tra white noise bằng biểu đồ tự tương quan
pyplot.figure()
autocorrelation_plot(residual.dropna())
pyplot.title('ACF của Residual')
pyplot.savefig('hinh2_acf_residual.png')
pyplot.show()
