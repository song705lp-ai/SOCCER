import streamlit as st
import random

if 'players' not in st.session_state:
    st.session_state.players = []
if 'match_results' not in st.session_state:
    st.session_state.match_results = None

st.set_page_config(page_title="소셜 축구 11대11 매칭 시스템", layout="centered")

st.title("소셜 축구 11대11 밸런스 매칭 시스템")
st.caption("AI 기반 가중치 매칭 알고리즘 및 경기 후 상호 평점(MMR) 반영 시스템")

st.subheader("1단계: 선수 등록 및 대기열 신청")
with st.form("register_form", clear_on_submit=True):
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        name = st.text_input("선수 이름", placeholder="이름 또는 닉네임 입력")
    with col2:
        position = st.selectbox("선호 포지션", ["FW", "MF", "DF", "GK"])
    with col3:
        skill = st.slider("주관적 실력 수준 (Level)", 1, 5, 3)
    
    submit_btn = st.form_submit_button("대기열 등록")
    if submit_btn:
        if name.strip():
            st.session_state.players.append({
                "name": name.strip(),
                "position": position,
                "skill": float(skill),
                "manner": 0,
                "matches": 0
            })
            st.success(f"{name} 선수 등록이 완료되었습니다. (포지션: {position}, 실력: {skill})")
        else:
            st.error("이름을 정확히 입력해주십시오.")

if st.button("테스트용 임의 데이터 22명 일괄 등록"):
    test_names = ["손흥민", "이강인", "김민재", "황희찬", "조현우", "설영우", "황인범", "이재성", 
                  "백승호", "주민규", "엄원상", "양민혁", "기성용", "이청용", "구자철", "박지성", 
                  "이영표", "안정환", "이동국", "김병지", "송종국", "최진철"]
    st.session_state.players = []
    for i in range(22):
        pos = "GK" if i < 2 else random.choices(["FW", "MF", "DF"], weights=[40, 40, 20])[0]
        st.session_state.players.append({
            "name": test_names[i],
            "position": pos,
            "skill": float(random.randint(1, 5)),
            "manner": 0,
            "matches": 0
        })
    st.success("테스트용 데이터 22명 등록이 완료되었습니다.")

current_count = len(st.session_state.players)
st.metric(label="현재 매칭 대기열 인원", value=f"{current_count} / 22 명")

if st.session_state.players:
    with st.expander("현재 대기열 전체 명단 조회"):
        for p in st.session_state.players:
            st.text(f"- {p['name']} ({p['position']}, 실력: Level {p['skill']:.1f})")

st.subheader("2~3단계: 가중치 적용 및 밸런스 매칭 알고리즘 실행")
if st.button("매칭 알고리즘 실행", type="primary"):
    if len(st.session_state.players) < 22:
        st.error(f"매칭 최소 인원이 부족합니다. 11대11 경기를 위해 22명이 필요합니다. (현재: {len(st.session_state.players)}명)")
    else:
        queue = st.session_state.players[:]
        gks = [p for p in queue if p['position'] == 'GK']
        dfs = [p for p in queue if p['position'] == 'DF']
        mfs = [p for p in queue if p['position'] == 'MF']
        fws = [p for p in queue if p['position'] == 'FW']

        selected = []
        selected.extend(gks[:2])
        selected.extend(dfs[:6])

        needed = 22 - len(selected)
        leftovers = mfs + fws + gks[2:] + dfs[6:]
        leftovers.sort(key=lambda x: x['skill'], reverse=True)
        selected.extend(leftovers[:needed])

        selected.sort(key=lambda x: x['skill'], reverse=True)
        team_a, team_b = [], []
        
        for i, player in enumerate(selected):
            sum_a = sum(p['skill'] for p in team_a)
            sum_b = sum(p['skill'] for p in team_b)
            if i % 2 == 0:
                if sum_a <= sum_b: team_a.append(player)
                else: team_b.append(player)
            else:
                if sum_b <= sum_a: team_b.append(player)
                else: team_a.append(player)
        
        st.session_state.match_results = (team_a, team_b)

if st.session_state.match_results:
    team_a, team_b = st.session_state.match_results
    score_a = sum(p['skill'] for p in team_a)
    score_b = sum(p['skill'] for p in team_b)

    st.info(f"알고리즘 분배 완료: 양 팀 전력 편차는 {abs(score_a - score_b):.1f}점 입니다.")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"### A팀 (총 전력: {score_a:.1f}점)")
        for p in team_a:
            st.write(f"- **{p['name']}** ({p['position']}) Lv.{p['skill']:.1f}")
    with col_b:
        st.markdown(f"### B팀 (총 전력: {score_b:.1f}점)")
        for p in team_b:
            st.write(f"- **{p['name']}** ({p['position']}) Lv.{p['skill']:.1f}")

    st.write("---")
    st.subheader("4단계: 경기 완료 후 상호 평점 및 데이터 갱신")
    st.caption("참여 선수에 대한 평가를 진행합니다. 해당 데이터는 시스템에 즉시 반영됩니다.")
    
    all_matched_players = team_a + team_b
    for idx, player in enumerate(all_matched_players):
        c_name, c_btn1, c_btn2 = st.columns([2, 1, 1])
        with c_name:
            st.write(f"**{player['name']}** ({player['position']})")
        with c_btn1:
            if st.button("매너 우수", key=f"manner_{idx}"):
                player['manner'] += 1
                st.toast(f"{player['name']} 선수의 매너 점수가 반영되었습니다.")
        with c_btn2:
            if st.button("실력 우수", key=f"skill_{idx}"):
                player['skill'] += 0.2
                st.toast(f"{player['name']} 선수의 실력 데이터가 상향 조정되었습니다.")

    if st.button("경기 종료 및 시스템 초기화", type="secondary"):
        st.session_state.players = []
        st.session_state.match_results = None
        st.rerun()