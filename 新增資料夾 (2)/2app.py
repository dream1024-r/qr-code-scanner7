import streamlit as st
import cv2
import numpy as np
from PIL import Image
import io

st.title("📷 QR Code 掃描器 - OpenCV 版")

# 建立容器，避免 removeChild 錯誤
image_placeholder = st.empty()
result_placeholder = st.empty()

uploaded_file = st.file_uploader("請上傳 QR Code 圖片", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    # 讀取圖片
    image = Image.open(uploaded_file).convert("RGB")
    image_placeholder.image(image, caption="上傳的圖片", use_container_width=True)

    # 轉換為 OpenCV BGR 格式
    img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    # 建立 QR Code 偵測器
    detector = cv2.QRCodeDetector()

    # 嘗試偵測多個 QR Code
    try:
        result = detector.detectAndDecodeMulti(img)
        if result is not None and len(result) == 3:
            data_list, bbox_list, _ = result
        else:
            data_list, bbox_list = [], None
    except:
        data_list, bbox_list = [], None

    # 如果沒有多個 QR Code，嘗試單個偵測
    if not data_list or all(d == "" for d in data_list):
        single_data, bbox, _ = detector.detectAndDecode(img)
        if single_data:
            data_list = [single_data]
            bbox_list = [bbox]

    # 顯示結果與標記
    if data_list and any(d for d in data_list):
        output_img = img.copy()
        qr_contents = []

        for i, data in enumerate(data_list):
            if data:
                qr_contents.append(f"QR Code {i+1}: {data}")
                if bbox_list is not None and isinstance(bbox_list[i], np.ndarray):
                    points = np.int32(bbox_list[i]).reshape(-1, 2)
                    cv2.polylines(output_img, [points], True, (0, 255, 0), 3)

        # 顯示標記後圖片
        result_placeholder.image(cv2.cvtColor(output_img, cv2.COLOR_BGR2RGB), caption="📍 偵測結果", use_container_width=True)

        # 提供下載 QR Code 內容
        qr_text = "\n".join(qr_contents)
        qr_bytes = io.BytesIO(qr_text.encode("utf-8"))
        st.download_button(
            label="💾 下載 QR Code 內容 (TXT)",
            data=qr_bytes,
            file_name="qr_codes.txt",
            mime="text/plain"
        )
    else:
        result_placeholder.error("❌ 沒有偵測到 QR Code")
