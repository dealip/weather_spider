import os
from core.get_code import load_city_code_csv, get_district, get_district_code

# 项目根目录（自动获取，避免绝对路径问题）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------- 爬虫配置 ----------------------
# User-Agent库
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36 Edg/144.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 QuarkPC/6.3.5.718",
]
# 中国天气网基础URL
WEATHER_BASE_URL = "https://www.weather.com.cn/weather/"
# 城市编码文件路径
CITY_CODE_FILE_PATH = os.path.join(BASE_DIR, "data", "city_code.csv")
# 加载城市编码数据
city_list = load_city_code_csv(CITY_CODE_FILE_PATH)
# 提取区县名称和编码
district_names = get_district(city_list)
district_codes = get_district_code(city_list)
weather_target_urls = []
for district in district_codes:
    weather_target_urls.append(f"{WEATHER_BASE_URL}{district}.shtml")

# 验证列表长度一致性
if len(district_names) != len(weather_target_urls):
    raise ValueError(
        f"区县名称和URL列表长度不一致: {len(district_names)} vs {len(weather_target_urls)}"
    )

# 验证列表不为空
if not district_names or not weather_target_urls:
    raise ValueError("区县名称或URL列表为空，请检查city_code.csv文件")

# ---------------------- 数据库配置 ----------------------
# SQLite数据库文件路径
DB_FILE_PATH = os.path.join(BASE_DIR, "db", "weather_data.db")
WEATHER_TABLE_NAME = "city_7d_weather"

# ---------------------- 定时任务配置 ----------------------
# 每天定时执行时间（小时：分钟，这里配置早8点）
SCHEDULE_TIME = "08:00"

# ---------------------- 日志配置 ----------------------
# 日志文件路径
LOG_FILE_PATH = os.path.join(BASE_DIR, "logs", "weather_spider.log")
# 日志级别（DEBUG/INFO/WARNING/ERROR/CRITICAL）
LOG_LEVEL = "INFO"

# ---------------------- 导出数据配置 ----------------------
# 导出数据文件路径
EXPORT_DATA_PATH = os.path.join(BASE_DIR, "export_data")
