import requests
import streamlit as st

st.title("🚗 台北市即時停車位查詢（自動辨識行政區）")

# 使用者輸入
keyword = st.text_input("請輸入地區或名稱（例如：台北市南港區、信義區、流行音樂中心）", "台北市南港區")

# 移除常見縣市前綴以便模糊搜尋
for prefix in ["台北市", "新北市", "桃園市", "基隆市"]:
    keyword = keyword.replace(prefix, "")
keyword = keyword.strip()

# 地標別名對應表
alias_map = {
    "台北流行音樂中心": "市民大道八段99號",
    "北流": "市民大道八段99號",
}
if keyword in alias_map:
    keyword = alias_map[keyword]

# 抓取資料
desc_url = "https://tcgbusfs.blob.core.windows.net/blobtcmsv/TCMSV_alldesc.json"
avail_url = "https://tcgbusfs.blob.core.windows.net/blobtcmsv/TCMSV_allavailable.json"

desc_data = requests.get(desc_url).json()
avail_data = requests.get(avail_url).json()

# 整理即時剩餘車位資料
avail_dict = {p["id"]: p["availablecar"] for p in avail_data["data"]["park"]}

# 搜尋並顯示結果
count = 0
for item in desc_data["data"]["park"]:
    name = item["name"]
    address = item["address"]
    area = item["area"]

    # 自動補全地址資訊（例如：南港區 → 台北市南港區）
    full_address = f"台北市{area}{address}"

    # 搜尋比對邏輯
    if keyword.lower() in name.lower() or keyword.lower() in full_address.lower():
        total = item["totalcar"]
        pid = item["id"]
        available = avail_dict.get(pid, "不明")
        if isinstance(available, int) and available < 0:
            available = "不明"

        st.write(f"**{name}**（{full_address}）→ 剩餘 {available}/{total} 位")
        count += 1

if count == 0:
    st.warning("找不到符合條件的停車場，請嘗試輸入區名（例如：信義、南港、中山）或地標名稱。")
