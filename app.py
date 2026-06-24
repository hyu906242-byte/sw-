import json
import os
from datetime import datetime
from collections import Counter

import pandas as pd
import streamlit as st
import altair as alt

DATA_FILE = "students.json"

CATEGORY_KEYWORDS = {
    "문법": {
        "관계대명사": ["관계대명사", "which", "who", "that", "whom", "whose"],
        "시제": ["시제", "현재완료", "과거", "현재", "미래", "have p.p", "had p.p", "완료"],
        "수동태": ["수동태", "be p.p", "passive", "was made", "is used"],
        "가정법": ["가정법", "if", "would", "could", "should have", "were"],
        "분사/동명사": ["분사", "동명사", "to부정사", "gerund", "participle", "ing", "to v"],
        "전치사/접속사": ["전치사", "접속사", "because", "although", "however", "in spite of", "despite"],
    },
    "독해": {
        "주제/제목 찾기": ["주제", "제목", "main idea", "topic", "title"],
        "세부내용 파악": ["세부", "일치", "불일치", "detail", "true", "not true"],
        "추론": ["추론", "infer", "imply", "suggest", "빈칸"],
        "문장 삽입/순서": ["삽입", "순서", "배열", "sentence order", "insert"],
    },
    "어휘": {
        "단어 뜻": ["어휘", "단어", "vocabulary", "meaning", "뜻"],
        "숙어/표현": ["숙어", "표현", "idiom", "phrase", "collocation"],
        "동의어/반의어": ["동의어", "반의어", "synonym", "antonym"],
    },
    "듣기": {
        "핵심 정보 듣기": ["듣기", "listening", "대화", "conversation"],
        "숫자/시간 듣기": ["시간", "숫자", "날짜", "가격", "time", "number"],
    },
}

HOMEWORK_BANK = {
    "관계대명사": ["관계대명사 기본 개념 정리", "who/which/that 구별 문제 15문항", "관계대명사 포함 독해 지문 2개 풀이"],
    "시제": ["현재/과거/현재완료 비교표 작성", "시제 선택 문제 20문항", "오답 문장 5개 직접 고쳐쓰기"],
    "수동태": ["능동태-수동태 변환 연습 15문항", "be p.p 형태 찾기", "수동태 문장 해석 훈련"],
    "가정법": ["가정법 과거/과거완료 공식 정리", "if절 해석 연습", "가정법 문장 10개 영작"],
    "분사/동명사": ["to부정사/동명사 목적어 구별", "분사구문 해석 연습", "문장 속 -ing 역할 표시"],
    "전치사/접속사": ["전치사 빈칸 20문항", "접속사 의미 정리", "because/although/however 문장 연결 연습"],
    "주제/제목 찾기": ["문단 첫문장과 마지막문장 표시", "주제문 한 문장으로 쓰기", "주제/제목 문제 5지문"],
    "세부내용 파악": ["지문 속 근거 문장 밑줄", "일치/불일치 문제 5지문", "선지별 근거 찾기"],
    "추론": ["빈칸 앞뒤 단서 표시", "추론 문제 5지문", "정답 근거를 한국어로 설명하기"],
    "문장 삽입/순서": ["연결어 표시", "대명사가 가리키는 대상 찾기", "문장 순서 문제 5개"],
    "단어 뜻": ["필수 단어 30개 암기", "예문 만들기", "단어 테스트 20문항"],
    "숙어/표현": ["자주 나오는 숙어 20개 정리", "숙어 빈칸 문제", "문장 속 표현 해석"],
    "동의어/반의어": ["동의어 묶음 정리", "반의어 카드 만들기", "어휘 변형 문제"],
    "핵심 정보 듣기": ["짧은 대화 듣고 핵심어 3개 적기", "스크립트 빈칸 채우기", "오답 대화 다시 듣기"],
    "숫자/시간 듣기": ["숫자/시간 받아쓰기", "가격/날짜 듣기 연습", "듣기 오답 스크립트 확인"],
    "기본": ["오답노트 정리", "틀린 문제 다시 풀기", "약한 단원 개념 복습"],
}

DAY_PLAN = [
    ("월요일", "개념 정리와 예문 확인"),
    ("화요일", "기초 문제 풀이"),
    ("수요일", "오답 원인 분석 및 오답노트 작성"),
    ("목요일", "응용 문제 풀이"),
    ("금요일", "독해/문장 적용 훈련"),
    ("토요일", "미니 테스트"),
    ("일요일", "한 주 복습 및 다음 목표 설정"),
]


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def analyze_weakness(text):
    text_lower = text.lower()
    scores = []
    for big, subs in CATEGORY_KEYWORDS.items():
        for sub, keywords in subs.items():
            count = 0
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    count += 1
            if count > 0:
                scores.append({"영역": big, "세부 약점": sub, "점수": count})
    if not scores:
        return [{"영역": "종합", "세부 약점": "기본", "점수": 1}]
    scores = sorted(scores, key=lambda x: x["점수"], reverse=True)
    return scores[:3]


def recommend_homework(weaknesses):
    recs = []
    for item in weaknesses:
        sub = item["세부 약점"]
        recs.extend(HOMEWORK_BANK.get(sub, HOMEWORK_BANK["기본"]))
    return list(dict.fromkeys(recs))[:8]


def create_weekly_plan(main_weakness):
    plan = []
    for day, task in DAY_PLAN:
        plan.append({"요일": day, "학습 계획": f"{main_weakness} 중심 - {task}"})
    return plan


def score_comment(score):
    if score >= 90:
        return "상위권입니다. 실수 줄이기와 고난도 문제 적용 훈련이 필요합니다."
    if score >= 75:
        return "기본기는 있지만 약한 단원에서 반복 오답이 나올 수 있습니다. 유형별 보완이 필요합니다."
    if score >= 60:
        return "기초 개념과 문제 적용 사이의 연결이 부족할 수 있습니다. 개념 복습과 쉬운 문제부터 시작하는 것이 좋습니다."
    return "기초 개념부터 다시 점검할 필요가 있습니다. 단어, 문장 해석, 기본 문법을 함께 관리해야 합니다."


st.set_page_config(page_title="AI 영어학습 도우미", page_icon="📘", layout="wide")
st.title("📘 AI 영어학습 도우미")
st.caption("학생의 성적과 오답 내용을 바탕으로 약점을 분석하고 맞춤형 숙제와 1주일 학습 계획을 추천합니다.")

menu = st.sidebar.radio("메뉴", ["학생 분석", "학습 기록", "프로그램 설명"])

data = load_data()

if menu == "학생 분석":
    st.header("1. 학생 정보 입력")
    with st.form("student_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("학생 이름", placeholder="예: 김유현")
            score = st.number_input("최근 영어 점수", min_value=0, max_value=100, value=70)
        with col2:
            test_type = st.selectbox("시험/학습 유형", ["내신", "모의고사", "단어 테스트", "독해 과제", "문법 과제", "기타"])
            date = st.date_input("기록 날짜")
        wrong_note = st.text_area(
            "오답 내용 입력",
            height=160,
            placeholder="예: 관계대명사 which/who 구별을 자주 틀림. 빈칸 추론 문제에서 앞뒤 문맥을 잘 못 잡음. 어휘 뜻을 몰라서 지문 해석이 느림.",
        )
        submitted = st.form_submit_button("분석하기")

    if submitted:
        if not name or not wrong_note:
            st.warning("학생 이름과 오답 내용을 입력해주세요.")
        else:
            weaknesses = analyze_weakness(wrong_note)
            homework = recommend_homework(weaknesses)
            main = weaknesses[0]["세부 약점"]
            weekly = create_weekly_plan(main)
            record = {
                "date": str(date),
                "name": name,
                "score": int(score),
                "test_type": test_type,
                "wrong_note": wrong_note,
                "weaknesses": weaknesses,
                "homework": homework,
                "weekly_plan": weekly,
            }
            data.append(record)
            save_data(data)

            st.success("분석 결과가 저장되었습니다.")
            st.subheader("2. 약점 분석 결과")
            st.dataframe(pd.DataFrame(weaknesses), use_container_width=True)
            st.info(score_comment(score))

            st.subheader("3. 맞춤 숙제 추천")
            for i, hw in enumerate(homework, 1):
                st.write(f"{i}. {hw}")

            st.subheader("4. 1주일 학습 계획")
            st.table(pd.DataFrame(weekly))

elif menu == "학습 기록":
    st.header("학생별 학습 기록")
    if not data:
        st.info("아직 저장된 기록이 없습니다. 학생 분석 메뉴에서 먼저 입력해주세요.")
    else:
        names = sorted(set(item["name"] for item in data))
        selected = st.selectbox("학생 선택", names)
        selected_data = [item for item in data if item["name"] == selected]
        df = pd.DataFrame(selected_data)
        st.subheader("기록 목록")
        st.dataframe(df[["date", "test_type", "score", "wrong_note"]], use_container_width=True)

        st.subheader("점수 변화")
        chart_df = df[["date", "score"]].copy()
        chart_df["date"] = pd.to_datetime(chart_df["date"])
        chart = alt.Chart(chart_df).mark_line(point=True).encode(
            x="date:T",
            y=alt.Y("score:Q", scale=alt.Scale(domain=[0, 100])),
            tooltip=["date:T", "score:Q"],
        )
        st.altair_chart(chart, use_container_width=True)

        st.subheader("자주 나타난 약점")
        weakness_list = []
        for item in selected_data:
            for w in item["weaknesses"]:
                weakness_list.append(w["세부 약점"])
        count_df = pd.DataFrame(Counter(weakness_list).items(), columns=["세부 약점", "빈도"])
        st.dataframe(count_df.sort_values("빈도", ascending=False), use_container_width=True)

elif menu == "프로그램 설명":
    st.header("프로그램 구현 설명")
    st.write("""
    이 프로그램은 영어 과외 학생들의 성적과 오답 내용을 기록하고, 오답 문장 속 키워드를 기반으로 약한 영역을 분석합니다.
    분석 결과에 따라 학생에게 필요한 숙제와 1주일 학습 계획을 자동으로 추천합니다.

    처음부터 완전한 AI 모델을 사용하는 대신, 실제 과외 현장에서 바로 사용할 수 있도록 규칙 기반 분석 방식으로 구현했습니다.
    예를 들어 오답 내용에 '관계대명사', 'which', 'who'가 포함되면 관계대명사 약점으로 분류하고,
    '주제', 'main idea'가 포함되면 독해의 주제 찾기 약점으로 분류합니다.

    향후에는 실제 오답지를 업로드하면 AI가 자동으로 문항별 약점을 분석하고,
    학생별 누적 데이터를 바탕으로 더 정교한 학습 계획을 생성하는 기능으로 발전시킬 수 있습니다.
    """)
