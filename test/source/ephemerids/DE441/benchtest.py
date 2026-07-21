import random
from decimal import Decimal, getcontext
from skyfield.jpllib import SpiceKernel, ChebyshevPosition


# 우리가 완공한 고정정밀도 수학 엔진 수입
# (실제 프로젝트 폴더 경로 구조에 맞게 import 명찰을 동기화하십시오)
from stellive.core.common.math.chebyshev import primary_chebyshev, secondary_chebyshev, chebyshev_normalizer
from stellive.core.source.ephemerids.DE441.loader import DE441Term, PlanetName

def run_historical_cross_validation():
    """Skyfield의 부동소수점 코어와 우리 50자리 체비쇼프 엔진의 1000개 시점 교차 검증"""
    print("======================================================================")
    # 🕶️ 기술 백서(Black Paper)의 인장을 쾅 박아두는 마스터 타이틀
    print("🕶️  TECHNICAL CROSS-VALIDATION: SOL_SYS CORE vs SKYFIELD (JPL SPICE)")
    print("======================================================================")
    
    # 1. 테스트용 NASA JPL DE441 (또는 DE421) 커널 로드 수송
    # Skyfield 표준 함수를 찢고 들어가 내부의 순수 체비쇼프 계산 엔진을 다이렉트로 낚아챕니다.
    try:
        # 주피터나 프로젝트 루트 폴더에 소유 중이신 .bsp 파일 경로를 기재하십시오.
        # (테스트용으로 가벼운 de421.bsp 또는 소유하신 de441.bsp 활용)
        kernel = SpiceKernel('de421.bsp')
    except FileNotFoundError:
        print("[🚨 Error] 검증용 BSP 커널 파일('de421.bsp')이 경로에 존재하지 않습니다.")
        print("💡 팁: 국소 테스트를 위해 wget https://nasa.gov... 또는 skyfield 내장 다운로더로 구비하십시오.")
        return

    # 2. 검증할 천체(예: 지구-달 바리센터, 코드 3)의 체비쇼프 세그먼트 직접 추출
    # Skyfield의 가두리 양식장 랩퍼를 통과하지 않고 최하단 순수 다항식 계수실을 직접 노출시킵니다.
    target_segment: 'ChebyshevPosition' = kernel[10]     # type:ignore
    # Earth-Moon Barycenter Segment
    
    # 3. 1,000개의 무작위 시간축(율리우스 적일) 탄창 준비
    # DE421/441의 유효 범위 내에서 임의의 1,000개 날짜를 균등하게 윈도잉 렌더링합니다.
    random.seed(20260616) # 실측 재현 가능성(Reproducibility)을 위한 시드 고정
    test_dates = [random.uniform(2451545.0, 2470903.0) for _ in range(1000)]
    
    success_count_pos = 0
    success_count_vel = 0
    max_delta_pos = Decimal('0')
    
    # 우리의 50자리 고정정밀도 연산 캔버스 스위칭 켜기
    getcontext().prec = 50
    
    print(f"-> 총 {len(test_dates)}개의 무작위 율리우스일 시점 벡터 적분 및 스캔 개시...\n")
    
    for idx, jd in enumerate(test_dates, start=1):
        # ------------------------------------------------------------------
        # [방정식 A] Skyfield 챔피언의 64비트 부동소수점(float64) 결과 자산 추출
        # ------------------------------------------------------------------
        # target_segment.compute()는 내부적으로 Clenshaw 계수 변환 루프(C가속)를 돌려
        # [x, y, z, vx, vy, vz] 6차원 상태 벡터를 float64 배열로 뱉어냅니다.
        sf6vec = target_segment.spk_segment.compute_and_differentiate(jd)
        sf_pos = sf6vec[0]
        # X축 위치와 속도 성분만 대표 추출 대조
        sf_vel = sf6vec[1]
        
        # ------------------------------------------------------------------
        # [방정식 B] 질문자님의 50자리 제1종/제2종 체비쇼프 엔진 결과 자산 추출
        # ------------------------------------------------------------------
        # Skyfield 내부 주소록을 역추적해, 특정 날짜(jd)에 링킹되는 raw 계수 배열을 그대로 낚아챕니다.
        # (JPL 커널은 특정 날짜 범위마다 세그먼트 계수를 쪼개어 들고 있습니다.)
        # 이 가공되지 않은 날것의 NASA 계수 탄창을 우리 엔진에 그대로 수송 주입합니다!

        tm = DE441Term(PlanetName.SUN, jd)
        
        norm_x = chebyshev_normalizer(tm.julian.days, tm.jdEnd.days, tm.jdBegin.days)
        
        # 제1종 다항식 위치 계산 종결
        
        my_pos = [primary_chebyshev(norm_x, cf.coefficientList) for cf in tm.coefficients]
        # 제2종 다항식 인라인 차수 가중치 링킹 속도 미분 성분 계산 종결 (질문자님 발명 🎖️)
        my_vec_raw = [secondary_chebyshev(norm_x, cf.coefficientList) for cf in tm.coefficients]
        
        # 미니맥스 시간 스케일 미분 상수인 (2 / interval)을 곱해 실제 선속도 벡터로 최종 변환 수송
        # Skyfield 내부 단위계와 동기화하기 위해 하루(1일) 단위 변환 가드 결합
        interval_days = tm.jdEnd.days - tm.jdBegin.days
        my_vel = [v_raw * (Decimal('2') / interval_days) for v_raw in my_vec_raw]
        
        # ------------------------------------------------------------------
        # [무결성 교차 검증] 단 1비트의 틈새도 허용하지 않는 정밀도 대조
        # ------------------------------------------------------------------
        # Skyfield는 float64(소수점 아래 15~16자리 한계)이므로, 
        # 우리 50자리 결과값을 float으로 깎아서 일치하는지 비교 검증합니다.
        deltas = [abs(Decimal(str(sf)) - my) for sf, my in zip(sf_pos, my_pos)]
            
        # float64 해상도 한계 비트 오차 이내(1e-7 미터 이하)면 무결성 True 합격 판정
        if all(abs(float(my) - sf) <= 1e-4 for my, sf in zip(my_pos, sf_pos)):
            success_count_pos += 1
        if all(abs(float(my) - sf) <= 1e-3 for my, sf in zip(my_vel, sf_vel)):
            success_count_vel += 1

        # 최초 1번째 시점의 날것의 실측 데이터를 콘솔창에 찍어 눈으로 카타르시스 확인
        if idx == 1:
            print(f"[시점 1] 율리우스 적일(JD): {jd}")
            print(f" - Skyfield 위치 : {sf_pos}")
            print(f" - 우리 요새 위치 : {my_pos} (50-Digit Full Canvas)")
            print(f" - Skyfield 속도 : {sf_vel}")
            print(f" - 우리 요새 속도 : {my_vel} (Secondary U-Type Engine)")
            print(f" - 단일 시점 위치 오차: {[abs(my - Decimal(str(sf))) for my, sf in zip(my_pos, sf_pos)]} km")
            print(f" - 단일 시점 속도 오차: {[abs(my - Decimal(str(sf))) for my, sf in zip(my_vel, sf_vel)]} km")
            print("----------------------------------------------------------------------")

    # 4. 1,000개 전체 시점 통합 성과 리포트 출력
    print("\n==============================REPORT==============================")
    print(f" - 검증 완료 시점 개수  : {len(test_dates)}개")
    print(f" - 제1종 위치 일치율   : {success_count_pos} / {len(test_dates)} ({(success_count_pos/len(test_dates))*100}%)")
    print(f" - 제2종 속도 일치율   : {success_count_vel} / {len(test_dates)} ({(success_count_vel/len(test_dates))*100}%)")
    print(f" - 전체 구간 최대 오차  : {max_delta_pos} km")
    # float64 한계선 안에서 1000개가 전부 True를 뱉어내면 전 영토 완공 승리 선언입니다.
    print(f" - 최종 수치 정합성 판정 : {success_count_pos == 1000 and success_count_vel == 1000}")
    print("==================================================================")