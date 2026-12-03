from flask import Flask, render_template, jsonify
import requests
import time
import re
from bs4 import BeautifulSoup

app = Flask(__name__, template_folder='templates')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'X-Requested-With': 'XMLHttpRequest',
    'Accept': 'application/json, text/javascript, */*'
}

URL_DMS_ANDON = "http://192.168.93.10/display/display/check_status"
URL_FINISHGOODS = "http://192.168.93.10:81/display/production-dashboard-api/public/dashboard/data"

dms_plan_cache = {}

@app.route('/api/dashboard-data')
def get_dashboard_data():
    global dms_plan_cache
    
    # 1. PARSING PLAN DARI DMS (Port 80)
    try:
        res_dms = requests.post(URL_DMS_ANDON, data=[
            ('glob_var[var_plant][]', '1'),
            ('glob_var[var_line][]', '31'),
            ('glob_var[var_line][]', '32'),
            ('glob_var[var_line][]', '33'),
            ('glob_var[var_process][]', '3'),
            ('glob_var[var_call][]', '1'),
            ('glob_var[var_call][]', '2'),
            ('glob_var[var_call][]', '3'),
            ('glob_var[var_call][]', '4'),
            ('glob_var[var_call][]', '7'),
            ('display_id', '3')
        ], headers=HEADERS, timeout=3)

        if res_dms.status_code == 200:
            dms_json = res_dms.json()
            html_raw = str(dms_json.get('data', '')) + str(dms_json)

            part_matches = re.findall(r'([A-Z]{3}\d{8,12})', html_raw)
            for part in set(part_matches):
                part_clean = part.upper()
                idx = html_raw.find(part)
                if idx != -1:
                    snippet = html_raw[idx:idx+350]
                    target_match = re.search(r'(?:target|plan)[\s:<]*?(\d+)', snippet, re.IGNORECASE)
                    if target_match:
                        dms_plan_cache[part_clean] = int(target_match.group(1))
                    else:
                        numbers = [int(n) for n in re.findall(r'\b\d+\b', snippet) if int(n) not in [3, 31, 32, 33, 0]]
                        if len(numbers) >= 2:
                            dms_plan_cache[part_clean] = numbers[1] if numbers[1] > 0 else numbers[0]
                        elif len(numbers) == 1:
                            dms_plan_cache[part_clean] = numbers[0]
    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] Info DMS Fetch Error: {e}")

    # 2. TARIK ACTUAL FINISHGOODS & KELOMPOKKAN BERDASARKAN AREA
    grouped_areas = {
        "AREA CSKD": [],
        "AREA ACQ": [],
        "AREA INLINE & ASSEMBLY": [],
        "LAIN-LAIN": []
    }

    try:
        res_fg = requests.get(URL_FINISHGOODS, headers=HEADERS, timeout=3)
        if res_fg.status_code == 200:
            fg_json = res_fg.json()
            lines = fg_json.get('lines', [])

            for line in lines:
                machine_name = line.get('line_name') or line.get('line_code') or 'Line'
                part_no = str(line.get('material_code', '')).strip().upper()
                actual_qty = int(line.get('total_qty', 0))
                plan_target = dms_plan_cache.get(part_no, 0)

                if plan_target == 0:
                    try:
                        plan_target = int(line.get('target_qty', 0))
                    except (ValueError, TypeError):
                        plan_target = 0

                percentage = round((actual_qty / plan_target * 100), 1) if plan_target > 0 else 0

                card_info = {
                    'machine_name': machine_name,
                    'part_name': line.get('material_name') or '-',
                    'part_no': part_no or '-',
                    'plan': plan_target,
                    'actual': actual_qty,
                    'percentage': percentage,
                    'status': line.get('status', 'RUN')
                }

                # Penentuan Area
                m_upper = machine_name.upper()
                if 'CSKD' in m_upper:
                    grouped_areas["AREA CSKD"].append(card_info)
                elif 'ACQ' in m_upper:
                    grouped_areas["AREA ACQ"].append(card_info)
                elif 'INLINE' in m_upper or 'ABA' in m_upper:
                    grouped_areas["AREA INLINE & ASSEMBLY"].append(card_info)
                else:
                    grouped_areas["LAIN-LAIN"].append(card_info)

    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] Error Finishgoods: {e}")

    # Clean up area kosong
    final_grouped = {k: v for k, v in grouped_areas.items() if len(v) > 0}

    return jsonify({
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'grouped_areas': final_grouped
    })

@app.route('/')
def index():
    # Kirim parameter timestamp agar browser tidak meng-cache file HTML
    return render_template('index.html', version=time.time())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8082, debug=True)