import os
import json
import time
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__, static_folder='static')
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 샘플 데이터 로드
with open('data/hospitals.json', 'r', encoding='utf-8') as f:
    hospitals = json.load(f)
with open('data/pharmacies.json', 'r', encoding='utf-8') as f:
    pharmacies = json.load(f)

# 룰베이스 분석 맵
SYMPTOM_RULES = {
    "호흡곤란": {
        "urgency": "매우 높음",
        "conditions": ["심부전", "폐수종", "기도 폐쇄"],
        "first_aid": ["안정을 취하게 함", "목줄 등 압박 제거", "즉시 산소 공급 가능한 병원 이동"],
        "action": "즉시 24시 응급 동물병원으로 이동하세요."
    },
    "출혈": {
        "urgency": "높음",
        "conditions": ["외상", "내부 출혈", "응고 장애"],
        "first_aid": ["깨끗한 거즈로 압박 지혈", "상처 부위 심장보다 높게 유지"],
        "action": "지혈을 시도하며 가까운 병원을 방문하세요."
    },
    "의식저하": {
        "urgency": "매우 높음",
        "conditions": ["저혈당", "열사병", "뇌손상"],
        "first_aid": ["고개를 옆으로 돌려 기도 확보", "체온 확인", "자극을 주지 않음"],
        "action": "즉시 응급실로 이동하세요."
    },
    "구토": {
        "urgency": "보통",
        "conditions": ["식이 장애", "이물 섭취", "췌장염"],
        "first_aid": ["금식 유지", "탈수 방지를 위해 소량의 물 급여"],
        "action": "반복될 경우 병원 진료를 권장합니다."
    }
}

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    pet_type = request.form.get('pet_type')
    symptoms = request.form.getlist('symptoms')
    description = request.form.get('description', '')
    
    # 사진 처리 (EXIF 제거 로직은 실제 구현 시 라이브러리 필요, 여기선 저장만 시뮬레이션)
    file = request.files.get('photo')
    filename = None
    if file:
        filename = secure_filename(f"{int(time.time())}_{file.filename}")
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        # 로그 저장 시뮬레이션
        with open('upload_log.txt', 'a') as log:
            log.write(f"{filename}, system, {time.ctime()}\n")

    # 분석 로직 (간단한 룰 매핑)
    result = {
        "urgency": "보통",
        "estimated_conditions": ["상세 진찰 필요"],
        "first_aid": ["반려동물을 편안하게 해줌"],
        "recommended_action": "가까운 동물병원에 문의하세요."
    }

    for s in symptoms:
        if s in SYMPTOM_RULES:
            # 가장 심각한 증상 기준으로 업데이트 (단순화)
            rule = SYMPTOM_RULES[s]
            result = rule
            break

    return jsonify(result)

@app.route('/api/nearby', methods=['GET'])
def nearby():
    lat = float(request.args.get('lat', 37.5665))
    lng = float(request.args.get('lng', 126.9780))
    
    # 실제 거리에 따른 필터링 대신 샘플 데이터 반환
    return jsonify({
        "hospitals": hospitals,
        "pharmacies": pharmacies
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
