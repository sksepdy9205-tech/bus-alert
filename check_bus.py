import os
import requests

# 테스트 시 아래 3줄을 내일 날짜("2026-12-02", "20261202", "2026. 12. 2. 수")로 바꿔 실행 후 원복
TARGET_DATE_DASH = "2026-12-02"
TARGET_DATE_COMPACT = "20270101"
TARGET_DATE_ALL = "2027. 1. 1. 금"

NTFY_TOPIC = os.environ["NTFY_TOPIC"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

def check_kobus(depr_cd, depr_nm):
    session = requests.Session()
    headers = {
        "User-Agent": UA,
        "Referer": "https://www.kobus.co.kr/main.do",
        "Origin": "https://www.kobus.co.kr",
    }
    session.get("https://www.kobus.co.kr/main.do", headers=headers, timeout=15)

    payload = {
        "deprCd": depr_cd,
        "deprNm": depr_nm,
        "arvlCd": "230",
        "arvlNm": "속초",
        "tfrCd": "",
        "tfrNm": "",
        "tfrArvlFullNm": "",
        "pathDvs": "sngl",
        "pathStep": "1",
        "crchDeprArvlYn": "N",
        "deprDtm": TARGET_DATE_COMPACT,
        "deprDtmAll": TARGET_DATE_ALL,
        "arvlDtm": TARGET_DATE_COMPACT,
        "arvlDtmAll": TARGET_DATE_ALL,
        "busClsCd": "0",
        "abnrData": "",
        "prmmDcYn": "N",
    }
    res = session.post("https://www.kobus.co.kr/mrs/alcnSrch.do", headers=headers, data=payload, timeout=15)
    res.raise_for_status()
    html = res.text

    no_bus = any(m in html for m in ["조회된 배차", "배차정보가 없", "배차정보가 존재하지", "자료가 없", "결과가 없"])
    has_bus = ("석" in html or "매진" in html) and ("원" in html or "고속" in html) and not no_bus
    print(f"[고속 {depr_nm}->속초] 배차있음={has_bus} (길이:{len(html)})")
    return has_bus

def check_txbus():
    session = requests.Session()
    headers = {
        "User-Agent": UA,
        "Referer": "https://txbus.t-money.co.kr/",
        "Origin": "https://txbus.t-money.co.kr",
    }
    session.get("https://txbus.t-money.co.kr/", headers=headers, timeout=15)

    payload = {
        "depr_Trml_Cd": "0511601",
        "arvl_Trml_Cd": "2482701",
        "depr_Trml_Nm": "동서울",
        "arvl_Trml_Nm": "속초",
        "depr_Dt": TARGET_DATE_DASH,
        "bef_Aft_Dvs": "D",
        "req_Rec_Num": "10",
        "depr_Time": "00:00",
        "ig": "1",
        "im": "0",
        "ic": "0",
        "iv": "0",
    }
    res = session.post("https://txbus.t-money.co.kr/otck/readAlcnList.do", headers=headers, data=payload, timeout=15)
    res.raise_for_status()
    html = res.text

    no_bus = any(m in html for m in ["조회된 배차", "배차정보가 없", "자료가 없", "결과가 없"])
    has_bus = ("원" in html) and ("좌석" in html or "매진" in html) and not no_bus
    print(f"[시외 동서울->속초] 배차있음={has_bus} (길이:{len(html)})")
    return has_bus

def main():
    opened = []
    if check_kobus("010", "서울경부"):
        opened.append("고속버스: 서울경부 -> 속초")
    if check_kobus("032", "동서울"):
        opened.append("고속버스: 동서울 -> 속초")
    if check_txbus():
        opened.append("시외버스: 동서울 -> 속초")

    if opened:
        msg = f"[배차 오픈] {TARGET_DATE_DASH}\n" + "\n".join(opened)
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=msg.encode("utf-8"),
            headers={"Title": "버스 배차 알림", "Priority": "high"},
            timeout=10,
        )
        print("알림 전송 완료")

if __name__ == "__main__":
    main()
