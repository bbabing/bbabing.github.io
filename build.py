# -*- coding: utf-8 -*-
"""이관우 플래너 — 보장분석·보상청구 자료실 정적 사이트 빌더.

블로그_초안_20261122/ 의 원고(01~32)와 website/content/ 의 신규 원고(33~39)를
시맨틱 HTML 페이지로 변환하고, 메인·주제 페이지·sitemap·robots·llms.txt를 만든다.
통이미지 없이 텍스트와 구조화 데이터로만 구성한다.
"""
import os
import re
import html
import json
import glob
import datetime

from media import POST_MEDIA, image_library

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(ROOT)
DRAFT_DIR = os.path.join(WORK, "블로그_초안_20261122")
CONTENT_DIR = os.path.join(ROOT, "content")
IMG_LIB = image_library()
IMG_LIB_STEM = {os.path.splitext(k)[0]: v for k, v in IMG_LIB.items()}
PH_RE = re.compile(r"^!\[[^\]]*\]\(images/([^)]+)\)$")


def ph_image(name):
    """자리 표시 파일 이름으로 이미지 정보를 찾는다(확장자 .png/.jpg 차이는 무시)."""
    return IMG_LIB.get(name) or IMG_LIB_STEM.get(os.path.splitext(name)[0])

BASE_URL = "https://bbabing.github.io"
SITE_NAME = "이관우 플래너 보장분석·보상청구 자료실"
BRAND = "이관우 플래너"
ORG = "신한금융플러스 인슈모아지점 보장케어센터"
BUILD_DATE = "2026-12-13"
KAKAO = "https://open.kakao.com/o/gyvDgeYi"
FORM = ("https://docs.google.com/forms/d/e/"
        "1FAIpQLSclzojfOWcNecYmhrVbUdE4MElqIkro4NMPWnrRKxKF8SGBDg/viewform")
CHECK = BASE_URL + "/check.html"
YOUTUBE = "https://www.youtube.com/@bbabing"
BLOG = "https://blog.naver.com/bbabing"
INSTA = "https://www.instagram.com/bbabing/"
THREADS = "https://www.threads.com/@bbabing"
TIKTOK = "https://www.tiktok.com/@bbabing"

# 검색엔진 등록·통계 (Google Search Console / 네이버 서치어드바이저 / Google Analytics 4)
GOOGLE_SITE_VERIFICATION = "nhqVNpFWoapluZFrPhf2apeRH2m-sHmz2xsGPQa7nIA"
NAVER_SITE_VERIFICATION = ""  # 발급되면 여기에 입력
GA_MEASUREMENT_ID = "G-G51WDJ4LQF"


def verification_meta():
    tags = [f'<meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}">']
    if NAVER_SITE_VERIFICATION:
        tags.append(f'<meta name="naver-site-verification" content="{NAVER_SITE_VERIFICATION}">')
    return "\n".join(tags)


def ga_snippet():
    if not GA_MEASUREMENT_ID:
        return ""
    gid = GA_MEASUREMENT_ID
    return (
        f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>\n'
        "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
        f"gtag('js',new Date());gtag('config','{gid}');</script>"
    )

CATS = {
    1: dict(slug="1-policy-check", short="내 보험 점검",
            name="내 보험 보장분석 · 리모델링",
            blurb="이미 가입한 보험이 제 역할을 하는지 증권 한 장으로 확인하는 글입니다. "
                  "보장분석, 중복·과납 점검, 갱신·만기 구조, 운전자보험과 유병자보험처럼 가입 조건이 갈리는 상품을 다룹니다."),
    2: dict(slug="2-indemnity", short="실손보험",
            name="실손보험 (1~5세대 · 청구)",
            blurb="1세대부터 5세대까지 실손보험의 구조와 청구 기준을 정리합니다. "
                  "도수치료·체외충격파·비급여 주사, 세대별 전환과 선택형 할인, 실손24 청구와 연말정산까지 다룹니다."),
    3: dict(slug="3-surgery-diagnosis", short="수술비·진단비",
            name="수술비 · 진단비 (암 · 뇌 · 심장)",
            blurb="암·뇌·심장 질환에서 진단비와 수술비가 실제로 어떻게 지급되는지 정리합니다. "
                  "주요치료비의 반복 지급 구조, 종수술비와 N대 수술비, 지급이 잘리는 지점을 사례로 다룹니다."),
    4: dict(slug="4-claim-documents", short="청구서류",
            name="병원별 · 질환별 보상청구서류",
            blurb="질환과 시술별로 실제 청구에 필요한 서류와, 서류 한 장에서 지급이 갈리는 지점을 정리합니다. "
                  "대장용종, 맘모톰·갑상선 고주파, 치과 보철처럼 오해가 많은 청구를 다룹니다."),
    5: dict(slug="5-business-insurance", short="사업장 보험",
            name="사업장 · 재난배상 · 단체보험",
            blurb="음식점·카페·매장·학원을 운영하는 사업자를 위한 보험 정리입니다. "
                  "재난배상책임보험 의무, 화재·시설 배상, 근재보험과 단체상해, 경영인정기보험의 세무 기준을 다룹니다."),
    6: dict(slug="6-family-insurance", short="가족 보험",
            name="어린이 · 부모님 · 가족보험",
            blurb="아이와 부모님, 가족 단위 보장을 정리합니다. "
                  "어린이보험 만기와 성인 전환, 부모님 치매·장기요양, 간병인보험, 가족 일상생활배상책임을 다룹니다."),
    7: dict(slug="7-consult", short="상담 안내",
            name="1:1 무료 체크 · 상담 안내",
            blurb="무료 보장분석과 보상 상담이 어떻게 진행되는지, 무엇을 준비하면 되는지, "
                  "개인정보를 어떻게 다루는지 안내합니다."),
}

P = [
    dict(num=1, src="01_공지_무료보장분석_상담안내.md", slug="notice-free-checkup", cat=7,
         desc="무료 보장분석·보상 상담을 어떻게 진행하는지, 상담에서 다루는 항목과 개인정보 처리 기준, 연락 방법을 정리했습니다.",
         rel=[2, 3, 14]),
    dict(num=2, src="02_보험증권_놓치는_3가지.md", slug="policy-3-mistakes", cat=1,
         desc="갱신형·비갱신형 혼동, 수술비와 진단비의 범위, 실손 세대와 중복 — 증권에서 가장 많이 놓치는 세 가지를 5분 점검표로 정리했습니다.",
         rel=[3, 12, 14]),
    dict(num=3, src="03_수술_입원_실손청구_체크리스트.md", slug="surgery-claim-checklist", cat=2,
         desc="무릎·관절 수술과 입원 전에 준비할 것, 퇴원할 때 챙길 서류, 진단명과 수술코드에서 지급액이 갈리는 지점을 단계별로 정리했습니다.",
         rel=[4, 13, 16]),
    dict(num=4, src="04_보험금_적게나올때_확인할것.md", slug="why-claim-differs", cat=1,
         desc="같은 수술인데 지급액이 다른 이유 다섯 가지와, 보험금이 적게 나왔을 때 확인하는 순서를 정리했습니다.",
         rel=[3, 18, 16]),
    dict(num=5, src="05_사업장_식당_단체보험_배상책임_가이드.md", slug="restaurant-group-insurance", cat=5,
         desc="식당·카페 사업장이 챙겨야 할 단체보험과 배상책임, 재난배상책임보험 의무 가입 기준과 보상 범위를 정리했습니다.",
         rel=[15, 21, 25]),
    dict(num=6, src="06_실손_도수치료_체외충격파_청구기준.md", slug="physical-therapy-claim", cat=2,
         desc="도수치료·체외충격파 실손 청구에서 1~4세대별 횟수·한도 기준과 지급 거절이 나오는 지점을 정리했습니다.",
         rel=[17, 12, 31]),
    dict(num=7, src="07_가족_일배책_누수_자기부담금.md", slug="family-liability-leak", cat=6,
         desc="가족 일상생활배상책임보험으로 아랫집 누수와 아이 사고를 보상받는 범위, 2020년 4월 기준 자기부담금 0원 조건을 정리했습니다.",
         rel=[19, 23, 2]),
    dict(num=8, src="08_암진단비_주요치료비.md", slug="cancer-main-treatment", cat=3,
         desc="암 진단비와 암 주요치료비의 차이, 비례형·정액형 구조 변화와 표적·면역항암 보장 기준을 정리했습니다.",
         rel=[28, 9, 18]),
    dict(num=9, src="09_뇌혈관_허혈성심장_진단비_순환계주요치료비.md", slug="brain-heart-diagnosis", cat=3,
         desc="뇌혈관·허혈성심장질환 진단비의 한계, 순환계 주요치료비와 산정특례 30일의 함정, 부정맥·심부전의 사각지대를 정리했습니다.",
         rel=[29, 8, 18]),
    dict(num=10, src="10_운전자보험_2026개정_변호사비_형사합의금.md", slug="driver-insurance-2026", cat=1,
         desc="2026년 개정된 운전자보험 변호사선임비용 자기부담 50%와 형사합의금·벌금 기준, 갈아타기 전 확인 항목을 정리했습니다.",
         rel=[30, 2, 12]),
    dict(num=11, src="11_간병인_치매_요양보험.md", slug="nursing-hospital-allowance", cat=6,
         desc="간병인보험 사용일당과 지원일당의 차이, 요양병원과 요양원에서 지급액이 갈리는 이유를 정리했습니다.",
         rel=[20, 23, 12]),
    dict(num=12, src="12_실손1_2세대_5세대전환_선택형할인특약.md", slug="indemnity-gen5-switch", cat=2,
         desc="1·2세대 실손의 5세대 전환 50% 할인과 선택형 할인특약을 비교하고, 유지와 전환 중 무엇을 기준으로 판단할지 정리했습니다.",
         rel=[34, 17, 6]),
    dict(num=13, src="13_실손24_병원청구서류_진단서절약.md", slug="silson24-documents", cat=2,
         desc="실손24로 끝나는 청구와 병원 서류를 떼야 하는 청구의 차이, 진단서 비용을 아끼고 한 번에 지급받는 기준을 정리했습니다.",
         rel=[16, 24, 22]),
    dict(num=14, src="14_유병자보험_325_355_3105_고지기준.md", slug="simplified-issue-325", cat=1,
         desc="유병자보험 325·355·3.10.5 고지 기준의 차이와 고혈압·당뇨·용종 이력이 있어도 보험료를 아끼는 방법을 정리했습니다.",
         rel=[27, 2, 32]),
    dict(num=15, src="15_사업장_화재배상_재난배상_시설소유자.md", slug="fire-disaster-liability", cat=5,
         desc="다중이용업소 화재배상·재난배상·시설소유자 배상책임의 차이와 상가 화재보험에 남는 보상 공백을 정리했습니다.",
         rel=[5, 21, 25]),
    dict(num=16, src="16_대장용종_제거_보험금_청구서류.md", slug="colon-polyp-claim", cat=4,
         desc="건강검진 대장용종 제거 후 실손·질병수술비·1~5종 수술비를 한 번에 청구하는 서류와 거절 사유를 정리했습니다.",
         rel=[24, 4, 13]),
    dict(num=17, src="17_도수치료_2027개정_실손세대별.md", slug="physical-therapy-2027", cat=2,
         desc="2027년 1월 도수치료 48회 확대 개정안과 1~5세대 실손별 청구 기준, 달라지는 점을 정리했습니다.",
         rel=[6, 12, 31]),
    dict(num=18, src="18_질병수술비_종수술비_N대수술비.md", slug="surgery-benefit-types", cat=3,
         desc="질병수술비·1~5종 종수술비·N대 수술비의 차이와 같은 수술에서 지급액이 갈리는 이유, 청구 함정을 정리했습니다.",
         rel=[4, 8, 16]),
    dict(num=19, src="19_어린이보험_30세_100세_혼합설계.md", slug="child-insurance-design", cat=6,
         desc="어린이보험 30세 만기와 100세 만기의 보험료·보장 차이, 만 15세 전에 정해야 하는 세 가지를 정리했습니다.",
         rel=[26, 23, 7]),
    dict(num=20, src="20_간병인보험_실손형전환_유지기준.md", slug="nursing-insurance-reform", cat=1,
         desc="간병인보험 실손형 전환 추진 배경과 기존 정액형 계약에서 확인할 요양병원 감액·180일 한도·8시간 조건을 정리했습니다.",
         rel=[11, 23, 12]),
    dict(num=21, src="21_근재보험_단체상해보험_사업주배상.md", slug="employer-liability", cat=5,
         desc="산재보험과 별개로 사업주가 배상하는 근재보험·단체상해보험·영업배상의 차이와 한도를 정리했습니다.",
         rel=[15, 5, 25]),
    dict(num=22, src="22_연말정산_실손청구_세액공제_12월체크.md", slug="year-end-deduction", cat=2,
         desc="연말정산 의료비 세액공제와 실손 청구의 관계, 12월 31일 전에 정리해야 하는 네 가지를 정리했습니다.",
         rel=[13, 6, 2]),
    dict(num=23, src="23_부모님_치매_장기요양_재가시설.md", slug="parents-dementia-care", cat=6,
         desc="부모님 치매보험금이 재가·요양원·요양병원에서 갈리는 이유와 장기요양 인정 기준을 정리했습니다.",
         rel=[11, 20, 7]),
    dict(num=24, src="24_맘모톰_갑상선고주파_청구서류.md", slug="mammotome-thyroid-claim", cat=4,
         desc="맘모톰·갑상선 고주파 시술에서 수술비가 0원이 되는 이유와 청구를 가르는 서류 기준을 정리했습니다.",
         rel=[16, 13, 3]),
    dict(num=25, src="25_경영인정기보험_손금산입4요건_개인사업자.md", slug="keyman-insurance-tax", cat=5,
         desc="경영인정기보험의 손금산입 4요건과 개인사업자 절세 설계에서 확인할 세무 기준을 정리했습니다.",
         rel=[21, 15, 2]),
    dict(num=26, src="26_어린이보험_30세_100세_성인전환.md", slug="child-insurance-conversion", cat=6,
         desc="어린이보험 30세·100세 만기에서 성인 전환 시 빠지는 특약과 전환 전에 볼 항목을 정리했습니다.",
         rel=[19, 23, 7]),
    dict(num=27, src="27_유병자보험_연말개편_분리심사.md", slug="simplified-issue-december", cat=1,
         desc="12월 14일 유병자보험 개편으로 달라지는 분리심사와 암·뇌·심장 이력자가 연말 전에 볼 네 가지를 정리했습니다.",
         rel=[14, 32, 2]),
    dict(num=28, src="28_암주요치료비_치료별반복_4가지함정.md", slug="cancer-treatment-limits", cat=3,
         desc="암 주요치료비가 치료별 반복 지급에서 잘리는 네 가지 함정 — 전이·호르몬제·병원 등급 기준을 정리했습니다.",
         rel=[8, 9, 18]),
    dict(num=29, src="29_순환계통합치료비_뇌심장_4가지함정.md", slug="circulatory-treatment-limits", cat=3,
         desc="순환계 통합치료비가 중환자실 입원에도 0원이 되는 이유와 혈전용해·재활에서 갈리는 네 가지 함정을 정리했습니다.",
         rel=[9, 8, 28]),
    dict(num=30, src="30_운전자보험_형사합의금_상해13급_공탁.md", slug="driver-insurance-settlement", cat=1,
         desc="운전자보험 형사합의금이 0원이 되는 상해 1~3급·공탁 서류 문제와 2026년 갈아타기 기준을 정리했습니다.",
         rel=[10, 2, 12]),
    dict(num=31, src="31_비급여실손_신장분사_체외충격파.md", slug="noncovered-injection-claim", cat=2,
         desc="도수치료가 막힌 뒤 늘어난 신장분사·체외충격파 청구에서 지급 거절을 피하는 세 가지 기준을 정리했습니다.",
         rel=[17, 6, 13]),
    dict(num=32, src="32_건강검진_고지의무_3가지기준.md", slug="health-check-disclosure", cat=1,
         desc="건강검진 재검·의심소견이 나왔을 때 보험 가입 전 확인할 고지의무 3개월·1년·5년 기준을 정리했습니다.",
         rel=[27, 14, 2]),
    dict(num=33, src="33_치아보험_임플란트_크라운_0원.md", slug="dental-insurance-claim", cat=4,
         desc="치아보험에서 임플란트·크라운이 0원이 되는 이유 — 발치 개수 기준 한도, 90일 면책과 감액기간, 사랑니 제외를 정리했습니다.",
         rel=[16, 13, 3]),
    dict(num=34, src="34_실손_선택형할인_5세대전환.md", slug="indemnity-switch-discount", cat=2,
         desc="1·2세대 실손의 선택형 할인과 5세대 전환을 비교했습니다. 비중증 한도·자기부담 변화, 3개월 철회와 6개월 복귀 기준까지 정리했습니다.",
         rel=[12, 17, 6]),
    dict(num=35, src="35_4세대실손_비급여할증_지급일함정.md", slug="indemnity-noncovered-surcharge", cat=2,
         desc="4세대 실손 비급여 보험료 차등제를 지급일 기준으로 정리했습니다. 갱신일 3개월 전 마감, 100만 원 경계선의 손익분기, 산정특례 제외 신청까지 12월에 확인할 네 가지입니다.",
         rel=[22, 17, 12, 34]),
    dict(num=36, src="36_건강검진전_90일_수술비_암진단비.md", slug="before-checkup-surgery-cancer", cat=3,
         desc="건강검진 전에 1~5종 수술비와 암·유사암 진단비를 먼저 세우는 이유를 정리했습니다. 365일 규칙과 91일째 보장개시일, 용종 제거가 수술로 잡히는 고지 기준까지입니다.",
         rel=[16, 32, 28]),
    dict(num=37, src="37_혈압_콜레스테롤_경계선_건강고지할인_비갱신.md", slug="borderline-health-discount", cat=1,
         desc="혈압·콜레스테롤 경계선에서 건강고지 할인형과 3대 주요치료비 비갱신을 고르는 기준입니다. 6~10년 고지 기간의 함정과 30년 총납입액 비교법을 정리했습니다.",
         rel=[32, 27, 28, 36]),
    dict(num=38, src="38_유병자_간편심사_355_335_325_체크리스트.md", slug="simplified-underwriting-355", cat=1,
         desc="유병자 간편심사 3·5·5 / 3·3·5 / 3·2·5의 차이와 3개월 칸 판정 기준을 정리했습니다. 당일입원·용종 제거·재검 소견이 어느 칸에 걸리는지 확인 순서까지입니다.",
         rel=[14, 27, 32, 36]),
    dict(num=39, src="39_유병자실손_부담보_대안비교.md", slug="simplified-indemnity-waiver", cat=2,
         desc="일반 실손이 막혔을 때 유병자 실손과 부담보 조건부 인수를 비교했습니다. 자기부담률·비급여 3종 제외, 5년 해제 조항과 손실 계산법을 정리했습니다.",
         rel=[12, 14, 31, 38]),
    dict(num=40, src="40_겨울동파누수_일배책_급배수특약_4가지기준.md", slug="winter-freeze-pipe-leak", cat=6,
         desc="겨울철 동파 누수에서 일배책과 급배수시설누출손해 특약이 각각 무엇을 보상하는지 정리했습니다. 임차인·임대인 관리 의무, 2020년 4월 약관, 90일 면책과 견적서 네 칸 나누기까지입니다.",
         rel=[7, 15, 2]),
    dict(num=41, src="41_무릎인공관절_부분치환_양측_줄기세포_4가지기준.md", slug="knee-replacement-surgery-benefit", cat=4,
         desc="무릎 인공관절·부분치환·양쪽 동시수술·줄기세포 주사에서 수술비가 0원이 되는 지점을 정리했습니다. 1~5종 표의 종수술비, 인공관절 특약의 부분치환 제외, 동시수술 1회 조항, 고시 등급과 고지의무까지입니다.",
         rel=[18, 3, 16]),
    dict(num=42, src="42_연말정산_보험료세액공제_4가지함정.md", slug="year-end-tax-insurance-credit", cat=6,
         desc="연말정산 보험료 세액공제 100만 원이 0원이 되는 네 가지 함정을 정리했습니다. 맞벌이 계약자·피보험자, 태아보험 출생 전 납입분, 부모님 기본공제 불일치, 12월 납부일과 실손보험금 의료비 차감까지입니다.",
         rel=[22, 2, 12]),
    dict(num=43, src="43_상가_임차자배상_음식물배상_4가지함정.md", slug="tenant-liability-food-delivery-insurance", cat=5,
         desc="상가 화재보험을 들었는데 건물주 구상권이 오는 이유를 임차자배상책임과 음식물배상 경계로 정리했습니다. 화재보험이 책임보험이 아니라는 대법원 판결, 한도·자기부담금·면책, 배달·포장 구외 담보, 선합의 함정까지입니다.",
         rel=[15, 21, 5]),
    dict(num=44, src="44_대장점막내암_유암종_4가지기준.md", slug="colon-mucosal-carcinoid-cancer-claim", cat=3,
         desc="직장 유암종과 대장점막내암에서 진단비가 500만 원과 5,000만 원으로 갈리는 지점을 정리했습니다. KCD 8차의 신경내분비종양 분류 변경, 작성자 불이익 원칙 판결, 약관의 대장점막내암 정의, 산정특례 V193과 병리 소견 우선 원칙, 3년 차액 청구까지입니다.",
         rel=[16, 24, 8]),
    dict(num=45, src="45_백내장_다초점렌즈_실손_수술비_4가지기준.md", slug="cataract-multifocal-lens-claim", cat=4,
         desc="백내장 다초점렌즈 수술에서 실손이 0원이 되고 정액 수술비는 따로 나오는 이유를 정리했습니다. 2016년 1월 1일 표준약관 개정과 다초점 렌즈 면책, 입원 6시간과 관찰 기록, 세극등현미경 진단, 1~5종 71항 1종과 양안 2회, '백내장 제외' 담보까지입니다.",
         rel=[3, 18, 24]),
    dict(num=46, src="46_보험리모델링_갈아타기_4가지함정.md", slug="insurance-remodeling-four-traps", cat=1,
         desc="보험 리모델링(갈아타기) 전에 확인할 네 가지 함정을 금감원 소비자경보 사례로 정리했습니다. 해약환급금 손실, 고혈압 약 복용 후 뇌·심혈관 부담보, 90일 면책 재시작, 보험연령 상승에 따른 보험료 인상과 함께 감액·감액완납·특약 배서, 보험업법 제97조 6개월 부활 청구까지입니다.",
         rel=[2, 8, 12]),
    dict(num=47, src="47_단체실손_개인실손_중지재개_4가지함정.md", slug="group-indemnity-suspend-resume", cat=2,
         desc="단체실손 때문에 개인실손을 중지한 뒤 겪는 네 가지 함정을 금감원 2026.5.19 민원사례 기준으로 정리했습니다. 퇴사 후 1개월 재개 기한, 이직 공백 회당 1개월·누적 3개월, 특약 실손의 주계약 해지, 재개 상품 선택(5세대)과 단체실손 중지 제도, 5세대 전환 철회 6개월·3개월, 다수보험 비례보상까지입니다.",
         rel=[2, 12, 34]),
    dict(num=48, src="48_부모님_간병치매보험_0원_4가지함정.md", slug="dementia-care-insurance-zero-claim", cat=6,
         desc="부모님 간병·치매보험이 0원이 되는 네 가지 함정을 금감원 약관 개선·민원사례와 대법원 판결로 정리했습니다. 가족 간병의 '유상' 정의와 증빙 서류, 장기요양등급 판정 전 사망, CDR 척도·90일·18개월, 2026.7.1 무기명 대리청구인과 3년 소멸시효까지입니다.",
         rel=[11, 20, 23]),
    dict(num=49, src="49_수술비보험_0원_질병수술비_종수술비_N대_4가지함정.md", slug="surgery-benefit-zero-four-traps", cat=3,
         desc="수술비보험이 0원이 되는 네 가지 함정을 금감원 2024.12.16 수술보험금 분쟁사례와 2026.1 분쟁조정, 한국소비자원 2026.6 피해예방주의보로 정리했습니다. 흡인·천자·진단 목적 시술, 수술분류표 미열거와 수술 방법, 신의료기술과 치료 필요성, 의료자문 대응과 함께 질병수술비·1~5종·N대 수술비의 판단 기준까지입니다.",
         rel=[18, 24, 3]),
    dict(num=52, src="52_무해지환급형_갱신형_4가지함정.md", slug="non-refund-renewable-insurance-traps", cat=1,
         desc="무해지환급형은 납입기간 중 해지환급금이 0원이고 계약대출·자동대출납입·감액완납도 막힙니다. 주계약이 비갱신이어도 특약이 갱신형이면 보험료가 오르는 네 가지 함정을 금융위 2020.11.18·2024.11.7 자료와 금감원 안내·제재로 정리했습니다. 감액·특약 정리·납입면제 범위와 해지 전 세 가지까지입니다.",
         rel=[2, 37, 46]),
    dict(num=51, src="51_허리시술_신경성형술_신경차단술_수술비0원_4가지함정.md", slug="spine-injection-surgery-benefit-claim", cat=4,
         desc="신경성형술·신경차단술을 받고도 정액 수술비가 0원, 실손이 통원 한도로 줄어드는 네 가지 함정을 금감원 분쟁조정·실손 유의사항과 심평원 사례로 정리했습니다. 신경차단 제외 문구, 카테터 유착박리 기록, 1~5종 1종과 60일 제한, 입원 필요성과 청구 서류 네 가지까지입니다.",
         rel=[3, 18, 24]),
    dict(num=50, src="50_사장님_산재특례_vs_상해보험_4가지함정.md", slug="business-owner-workers-comp-vs-accident", cat=5,
         desc="1인 사업주가 다쳤을 때 산재보험이 0원이 되는 네 가지 지점을 2026년 보수등급 고시와 산재보험법 제124조, 상해보험 직업급수 개편과 직업 변경 통지 의무, 실손의 산재 본인부담 기준으로 정리했습니다. 사장님이 지금 증권에서 확인할 네 가지와 노란우산·지자체 산재보험료 지원까지입니다.",
         rel=[5, 15, 21]),
    dict(num=53, src="53_갑상선암_림프절전이_유사암_일반암_4가지기준.md", slug="thyroid-cancer-node-metastasis-similar-cancer", cat=3,
         desc="갑상선암(C73)과 림프절 전이(C77)가 함께 진단됐을 때 유사암인지 일반암인지, 진단비가 500만 원과 5,000만 원으로 갈리는 네 가지 기준을 정리했습니다. 대법원 2025.3.13. 2023다250746(원발부위 기준 조항 설명의무), 2025.4.3. 2023다245058(이중 지급 아닌 차액), 2025.5.15. 2023다274056과 금감원 제2019-17호·소비자분쟁조정위 2020.6.21. 결정, 2007.4·2011.4·2021.1 가입 시기별 약관, 2022.8 유사암 가입한도 축소까지 담았습니다.",
         rel=[44, 8, 24]),
    dict(num=54, src="54_본인부담상한제_자보_산재_지인할인_실손_4가지함정.md", slug="indemnity-exclusion-refund-offset-traps", cat=2,
         desc="본인부담상한제 환급금, 위험분담제 환급금, 교통사고 자동차보험 과실상계, 산재, 병원 지인할인으로 실손 청구가 0원이 되거나 환수되는 네 가지 함정을 정리했습니다. 대법원 2024.1.25. 2023다283913, 2024.7.11. 2024다223949, 2024.10.31. 2023다240916과 금감원 2025.3.10. 소비자 유의사항, 분쟁조정 제2020-9호·제2009-82호, 소비자경보 2022-12호, 2026년 본인부담상한액과 표준약관 감면 예외 3가지까지 담았습니다.",
         rel=[6, 47, 18]),
    dict(num=55, src="55_운전자보험_2개_보상2배_4가지함정.md", slug="driver-insurance-duplicate-proportional-traps", cat=1,
         desc="운전자보험을 두 개 들어도 보상이 두 배가 되지 않는 이유를 비용손해 비례보상, 2026년 1월 변호사선임비용 자기부담 50%·심급별 한도, 교통사고처리지원금 42일·공탁·상해 1~3급, 면책 네 가지로 정리했습니다. 금감원 소비자경보 2023-5호·2022-12호 원문과 분쟁조정위 제2026-3~5호(2026.5.13.), 공탁법 제5조의2·형사소송법 제294조의6, 특가법 제5조의13(스쿨존 사망은 벌금형 없음)까지 담았습니다.",
         rel=[10, 30, 2]),
    dict(num=56, src="56_태아보험_22주6일_Q코드_NICU_2026실손_4가지함정.md", slug="fetal-insurance-22weeks-qcode-nicu-traps", cat=6,
         desc="태아보험 22주 6일 이후에도 가입은 가능하지만, 선천이상 수술비·저체중아 입원일당 등 핵심 태아 특약은 보통 22주 6일 이내에 닫힙니다. 가입 시기와 1차 기형아 검사 전 가입, Q코드와 담보 별표 분류표(금감원 제2017-1호·제2010-83호, 대법원 2016다211224), NICU·저체중아 입원일당과 산모 고지·자녀등록(태아확정), 2026년 5월 6일 5세대 실손 표준약관의 태아 가입 예외(Q00~Q04 급여·F80~F89 18세·비급여 Q82.5)까지 네 가지 함정으로 정리했습니다.",
         rel=[19, 26, 2]),
    dict(num=57, src="57_하지정맥류_시술_실비_수술비_4가지함정.md", slug="varicose-vein-claim-four-traps", cat=4,
         desc="하지정맥류 시술(베나실·고주파·레이저)을 받고도 실비·수술비가 0원이 되는 네 가지 함정을 정리했습니다. 외모개선 목적 면책과 금감원 치료목적 판단기준(초음파 역류 0.5초·대퇴·슬와 1초), 대법원 2026.6.11. 선고 2026다202566과 2026년 9월 이후 입원 필요성 종합심사, 베나실 질병수술비 인정(금감원 제2021-22호)과 1~5종 23항·88항·1~7종 F252~F254 수술분류표, 5세대 실손 특약2와 필수 청구서류 6종까지 담았습니다.",
         rel=[3, 51, 18]),
    dict(num=58, src="58_학원_교습소_배상책임보험_4가지함정.md", slug="academy-liability-insurance-four-traps", cat=5,
         desc="학원·교습소 배상책임보험에 들었는데 0원이 되는 네 가지 함정을 정리했습니다. 기본 대인배상책임은 원장님의 법률상 배상책임이 성립해야 지급되고, 원장님 과실이 없으면 구내치료비·구내외치료비 특약이 있어야 1인당 3천만 원 한도에서 실제 치료비가 나옵니다(180일 초과 면책·위자료 제외). 서울특별시교육청 조례 1인당 1.5억·1사고당 학원 10억·교습소 5억·의료실비 3천만 원, 학원법 제23조 300만 원 이하 과태료, 대인만 넣으면 빠지는 재물과 다중이용업소 화재배상책임(수용인원 300명 이상), 통학차량·야외학습·간식 면책, 강사·직원 근로자 면책과 어린이놀이시설 사고배상책임보험까지 담았습니다.",
         rel=[15, 21, 43]),
    dict(num=59, src="59_미파열_뇌동맥류_I67.1_코일색전술_4가지함정.md", slug="unruptured-cerebral-aneurysm-i671-four-traps", cat=3,
         desc="미파열 뇌동맥류(I67.1) 코일색전술 후 뇌졸중 진단비가 0원이 되는 네 가지 함정을 정리했습니다. I67.1은 뇌혈관질환 진단비(I60~I69)에만 들어가고 뇌졸중(I60~I63·I65·I66)·뇌출혈(I60~I62) 별표 밖이며 I72 동맥류는 항목군부터 다릅니다(서울중앙지법 2019가합578121·2016가단5190672). 코일색전술 1~5종 표 88-1항 3종과 클립결찰술 59항 5종·88항 60일 단서·질병수술비 365일, 산정특례 V191(고시 제2026-162호 별표3·별첨1, 요양급여 5%·최대 30일)과 4세대 실손 비급여 할증 제외, 경동맥초음파와 CTA·MRA·TFCA 판독·고지의무·주요치료비까지 담았습니다.",
         rel=[9, 29, 18]),
    dict(num=60, src="60_요로결석_N20_체외충격파쇄석술_ESWL_4가지함정.md", slug="urinary-stone-eswl-claim-four-traps", cat=4,
         desc="요로결석(N20) 체외충격파쇄석술(ESWL)을 받고도 수술비가 0원이 되는 네 가지 함정을 정리했습니다. 정액 질병수술비·N대 질병수술비는 제4조 '수술의 정의에 해당하지 않는 시술' 예시에 체외 충격파 쇄석술을 두고(DB 매회지급·구약관은 확인), 1~5종 표 87항 E.S.W.L 2종(ESWT 제외)·1~7종·1~8종 표는 급여 수술코드 L091·L092 1종, 요관내시경·스텐트는 88-3항 1종입니다. 87항 60일 이내 2회 1회 간주와 다른 부위(요관→신장) 예외(금감원 제2010-9호), 실손 날짜별 통원 한도와 ESWT 연 12회 제한 구분, 자350 급여기준(고시 제2015-185호·제2020-19호, 하부요관 4mm 미만 1주 대기·재시술 5일·사전검사)과 심평원 2025.8.8. 설명자료, 응급실 응급의료관리료, 비뇨기과 소액 통원 간소화 예외와 청구서류 네 묶음까지 담았습니다.",
         rel=[18, 49, 3]),
    dict(num=61, src="61_미용실_피부관리실_배상책임보험_4가지함정.md", slug="beauty-salon-liability-four-traps", cat=5,
         desc="미용실·피부관리실·네일샵 배상책임보험에 들었는데 시술 사고가 0원이 되는 네 가지 함정을 정리했습니다. 일반 영업배상의 시설소유(관리)자 배상책임은 미용사·이용사 등 전문직업인 직업상 과실을 면책으로 두어(삼성화재 비즈앤안전 파트너 2601.8 2-1·2-2 제2조② 12호), 이·미용배상책임 특별약관(사업장 화재보험 2601.7 2-13, 비즈앤안전 파트너 2601.8 2-18, 현대해상 Hi2504 이·미용사배상책임보장)이 따로 있어야 시술 사고를 봅니다. 두피 상해 없는 모발만의 손해(11호·현대 24호), 얼굴·피부미용·네일·왁싱·유사의료행위(제1조 단서·5호·현대 22호), 2개월 미만 실습자 파마기·보증 손해 면책과 직원 재해·숍인숍 피보험자 함정, 미용업이 다중이용업 화재배상 의무가 아니라는 점(목욕장업만)과 11층 이상 건물주 특약부화재보험 의무(500만 원 이하 벌금), 세입자 원장님의 임차자(화재)배상·시설집기 화재·시설소유자 배상·이·미용배상책임 4종 조합까지 담았습니다.",
         rel=[5, 15, 43]),
    dict(num=62, src="62_어깨_회전근개파열_석회성건염_체외충격파_도수치료_4가지함정.md", slug="rotator-cuff-eswt-manual-therapy-four-traps", cat=4,
         desc="어깨 회전근개 파열·석회성 건염 치료 후 실비·수술비가 0원이 되는 네 가지 함정을 정리했습니다. 2026년 7월 1일 시행 금감원 체외충격파 분쟁조정기준(7개 부위·연 12회·부위당 6회·주 1회, 급성 회전근개 파열은 금기)과 5세대 실손 비중증 특약2 보상 제외, 도수치료 관리급여(1회 43,850원·본인부담 95%·주 2회·연 15회·최대 24회·선행 물리치료 2주 4회), 체외충격파 수술비 0원(87항 ESWT 제외·금감원 제2011-33호)과 회전근개 봉합술 1~5종 관절경 88-2항 2종·관혈 14항 1종·60일 1회, 1~7종 I181 1종, KCD M75.1·M75.3·M75.0·M75.5 vs S46.0과 기왕증 기여도(춘천지법 영월지원 2024가단12380·대법원 2017다20159), 입원 기준·필수 청구 서류까지 담았습니다.",
         rel=[51, 18, 3]),
    dict(num=63, src="63_헬스장_필라테스_PT샵_배상책임보험_4가지함정.md", slug="gym-pilates-pt-liability-four-traps", cat=5,
         desc="헬스장·필라테스·PT샵 배상책임보험을 들었는데도 0원이 되는 네 가지 함정을 정리했습니다. 체육시설법 제10조·제26조와 시행규칙 제25조 제3항의 소규모 체육시설업 6종(체력단련장업=헬스장 등) 의무 면제는 과태료만 면제한다는 점(민법 제750·756·758·390조, 약관규제법 제6조·제7조), 무과실 부상은 법률상 책임이 없으면 기본 담보 0원이고 구내치료비 특약(1인당 300만~500만 원 안팎·180일)이 있어야 치료비가 나온다는 점, 락커·탈의실 도난은 CCC 면책이라 물적손해확장(보관자 배상책임) 특약이 필요하고 임차 매장은 임차자배상·급배수 누출을 봐야 한다는 점, 프리랜서(3.3%) 강사는 증권의 피보험자·업무 범위 밖일 수 있고 직원 재해는 면책이라는 점까지 담았습니다.",
         rel=[15, 21, 43]),
    dict(num=64, src="64_가족일배책_전동킥보드_반려견_빌린물건_4가지함정.md", slug="family-daily-liability-four-traps", cat=6,
         desc="가족 일상생활배상책임보험(가족 일배책)을 들었는데도 0원이 되는 네 가지 함정을 정리했습니다. 전동킥보드(개인형 이동장치)와 스로틀·PAS+스로틀 겸용 전기자전거는 도로교통법상 원동기장치자전거(차량)라 약관의 차량 면책에 걸리고(대법원 2022도13430, 서울중앙지법 2024나45803, 수원지법 2024고정1296), 사람의 힘으로만 움직이는 일반 자전거와 4요건을 갖춘 PAS 전용 전기자전거는 자전거로 보아 보상 검토 대상입니다. 빌린 휴대폰·캠핑 텐트·드론 같은 소유·사용·관리 재물은 표준약관 제4조 제4호의 관리재물 면책(금감원 2026.1.9. 드론 사례), 가족형 피보험자는 기명 피보험자·배우자·생계 같이하는 동거 친족(민법 제777조)·생계 같이하는 별거 중 미혼자녀로 근로소득으로 생계를 독립한 자녀는 제외(금감원 2023.12.22.), 맹견은 동물보호법 제23조·시행령 제13조의 맹견배상책임보험(사망 8천만·다른 동물 200만)을 먼저 빼고 초과분만 보상하며, 자기부담금(누수 대물 50만·일반 대물 20만 안팎·대인 0원)·비례분담(상법 제725조의2)·사전 합의 동의(표준약관 제11조)까지 담았습니다.",
         rel=[40, 26, 46]),
    dict(num=65, src="65_영양제_수액_면역주사_실비0원_비급여주사_4가지함정.md", slug="noncovered-injection-iv-four-traps", cat=2,
         desc="영양제·수액·면역주사 같은 비급여 주사 후 실비가 0원이 되는 네 가지 함정을 정리했습니다. 5세대 비중증 특약2는 항암제·항생제(항진균제 포함)·희귀의약품을 제외한 주사치료의 행위·약제·치료재료 비용을 전면 제외하고, 영양제·비타민제는 약사법령 허가사항(효능·용법·용량)대로 쓴 경우 등 네 경로에 들어야 치료 목적으로 인정됩니다(금감원 2026.1. 분쟁조정사례는 의사 소견과 함께 객관적 의학 자료를 요구). 암 치료 종결 뒤 면역주사(서울중앙지법 2021나40753, 소비자분쟁조정위 2024.10.), 무릎 줄기세포 주사(금감원 소비자경보 2024-13호), 위험분담제 환급금(대법원 2024다223949), 거절·삭감 통보 시 서면 사유 요청(표준약관 제8조 10항)·심평원 진료비 확인제도·제3자 판정·소멸시효 3년까지 담았습니다.",
         rel=[12, 31, 35]),
    dict(num=66, src="66_협심증_I20_스텐트_부정맥_I48_4가지함정.md", slug="angina-stent-arrhythmia-four-traps", cat=3,
         desc="협심증(I20)·스텐트 시술 후 급성심근경색 진단비가 0원이 되는 네 가지 함정을 정리했습니다. 급성심근경색증 진단비는 I21~I23만 담고 협심증(I20)·불안정협심증(I20.0)·오래된 심근경색(I25.2)은 범위 밖이며 허혈성심장질환 진단비는 I20~I25입니다(금감원 제2017-18호·제2018-2호, CI 중대한 급성심근경색증은 약관상 특징 모두 충족). 심방세동(I48)·심부전(I50)·기타 부정맥(I49)·심근병증(I42)은 허혈성심장질환 밖이라 심혈관질환·특정심장질환·부정맥 진단비 괄호를 보고(현대해상 특정Ⅰ·KB 5.10.10 플러스 26.09), 발작성 심방세동은 홀터·이벤트 기록기로 심전도 포착 기록이 핵심입니다. 관상동맥조영술은 검사라 수술비 0원(금감원 2024.12.16., 대법원 2019다277119·2022다251643 상고기각), 스텐트 삽입술은 1~5종 88항 88-1항 3종·60일 2회 1회 단서·관혈 24항 5종, 1~7종·1~8종 급여 코드 F111·F112·F121·F122·F133 4종, 별도 PTCA 특약을 정리하고, 심장질환 산정특례 V192(고시 제2026-162호·제2026-243호 2026.12.1. 시행 별첨2, M6500~M6505·M6561~M6567·M6551~M6554·M6573~M6574 신설·부정맥 절제술·Alteplase, 5%·최대 30일, 조영술만은 대상 아님)와 4·5세대 실손 산정특례 할증 제외까지 담았습니다.",
         rel=[9, 29, 49]),
    dict(num=67, src="67_유병자_간편심사_325_355_4가지함정.md", slug="simplified-underwriting-325-355-four-traps", cat=1,
         desc="유병자 간편심사(325·355) 보험에 들고도 진단비가 0원이 되는 네 가지 함정을 정리했습니다. 추가검사(재검사) 필요소견은 이상 소견 뒤 더 정확한 진단을 위한 검사이고 치료 필요 없이 유지되는 정기검사·추적관찰은 빠지며(금감원 제2026-8호, 대법원 2016다228475), 청약일의 ○개월 전일부터 청약일까지 양 끝을 포함해 세는 고지기간(2024.12.20. 개정 표준사업방법서, 2025.4.1. 이후 약관), 임상시험 투약·채혈 1박 2일 입원을 질병으로 인한 입원으로 보지 않은 제2026-9호, 해지 제한(안 날부터 1개월·2년 무사고·3년, 상법 제651조)과 인과관계(제655조), 무사고 계약전환(삼성화재 THE FIT 2610.1 355·5형→일반고지형 1~4년)까지 담았습니다.",
         rel=[52, 53, 54]),
    dict(num=68, src="68_골절_깁스_핀제거_치아파절_4가지함정.md", slug="fracture-cast-pin-removal-four-traps", cat=4,
         desc="뼈가 부러져 깁스·수술까지 했는데도 보험금이 0원이 되는 네 가지 함정을 정리했습니다. 골절진단비는 상해로 KCD-9(2026.1.1. 시행) 골절 코드(S02~S92) 별표 안의 골절로 진단확정을 받아야 하고, S06 두개내손상·S03.2 치아 탈구·S93.4 발목 염좌·S93.2 인대 파열은 골절 코드가 아니며 판독지의 '의증·가능성·진구성' 표현만으로는 진단확정이 다퉈집니다(청주지법 2021나57739, 대법원 2022다303216). 5대골절은 S07·S12·S22.0~S22.1·S32·S72로 갈비뼈·손목·발목은 빠집니다. 깁스치료비는 둘레 전체를 감는 통깁스(Circular Cast)만 인정하고 부목(Splint Cast·반깁스)은 명시 제외하며(현대해상 '부목치료' 별도 특약 예외), 실손은 석고붕대료를 입원·외래 제비용에 포함하되 탈부착 보조기 구입비는 면책입니다(금감원 제2016-6호·제2016-16호). 치아파절 S02.5는 '치아파절 제외' 특약 밖이고 치수절제술(신경치료)·크라운 전 치아 삭제는 수술 불인정(대법원 2022다297984, 의정부지법 2021가단142438), 법랑질 성형술은 수술 인정 사례(인천지법 2021가소420087)이며, 핀(내고정물) 제거술은 1~5종 수술분류표에서 제외되고 상해·골절수술비는 같은 사고 1회 제한이라 골절철심제거수술비(급여·연간 1회한)·1~7·1~8종 체내고정장치 제거술 1종(I220)·실손으로 따로 확인합니다(금감원 제2011-55호·제2016-5호·제2009-76호).",
         rel=[3, 18, 49]),
    dict(num=69, src="69_암주요치료비_표적항암_중입자_90일면책_4가지함정.md", slug="cancer-major-treatment-cost-four-traps", cat=3,
         desc="암 진단비만 있고 표적항암·면역항암·중입자치료비가 0원이 되는 네 가지 함정을 정리했습니다. 일반 암주요치료비는 급여·비급여를 가리지 않고 암수술·항암방사선·항암약물치료를 받으면 정액을 지급하지만, 비급여(전액본인부담 포함) 암주요치료비는 전액본인부담(100:100)·비급여 치료만 지급하고 급여 항암제(산정특례 5%)·급여 수술은 0원이며(동양생명 엔젤New독특한 암치료보험 상품안내장 2025.10 개정), 식이·명상요법, 면역력 강화 치료, 후유증·합병증 치료, 호르몬 관련 치료제, 진찰료·입원료·마취료·검사료는 암 주요치료에서 빠집니다. 비례형은 2024.11.22. 금감원 행정지도로 신규 판매가 중단돼 지금은 정액형만 있습니다. 담보 이름의 '상급종합병원(국립암센터 포함)' 괄호 밖 병원은 0원, 지급 기간은 최초 암진단확정일부터 최대 10년(5년·만기형 있음)이고, 계약일부터 1년 경과 전 최초 진단확정 시 지급기간 내내 50%만 지급합니다(동양생명 약관). 표적항암 감액기간의 최초 처방일은 처방전 발급일 또는 실제 치료시작일입니다(금감원 분쟁판단기준 2024.12.3.). 중입자치료는 전액 비급여로 세브란스 연세암병원이 가동 중이고 서울대 2027·고려대 2028·서울아산 2031년 예정이며, 5세대 실손(2026.5.6. 시행, 표준약관 2026.8.28.)은 암 비급여를 특약1(연 5,000만 원·입원 30%·상급·종합병원 입원 자기부담 상한 500만 원)으로 보고 위험분담제 환급금은 실제 부담액에서 제외합니다(대법원 2024다223949). 항암 중간 향후 항암에 필수불가결한 요양병원 입원만 암 직접치료로 인정하고(대법원 2016다230164, 금감원 제2018-14호·제2018-15호, 창원지법 통영지원 2023가단14352), 90일 면책·원발부위 기준 분류조항은 설명하지 않으면 보험사가 주장하지 못합니다(대법원 2004다26164, 2023다250746·2023다245058·2024다313156).",
         rel=[44, 53, 49]),
    dict(num=70, src="70_운전자보험_변호사비_합의금_자기부담50_불송치_4가지함정.md", slug="driver-insurance-lawyer-fee-four-traps", cat=1,
         desc="운전자보험에 들고도 변호사비·합의금이 0원이 되는 네 가지 함정을 정리했습니다. 2026년 1월 신규 가입분부터 변호사선임비용은 실제 비용의 50% 자기부담 후 1·2·3심 심급별 한도(보통 심급당 500만 원 안팎, 상품별 상이)가 적용되고 2025년까지 가입 계약은 당시 약관이 유지됩니다(금감원 권고, 2025.11.). 경찰 조사·불기소·약식기소 단계는 기본 지급사유가 아니며 사망·중대법규위반 상해·상해 1~3급 등 사고 유형별 조항을 확인해야 합니다. 일반교통사고라도 자배법 시행령상 상해급수 1~3급이면 불송치로 종결돼도 약관상 독립된 지급사유에 해당하고 합의 시점의 중상해 이행 가능성으로 형사합의금 지급 대상이며(금감원 분조위 제2026-3~5호, 2026.5.13.), 약식명령·불기소 확정 등 형사절차 종결 후 합의는 제외됩니다. 중대법규위반 사고는 42일(6주) 이상 진단이 기본 요건으로 42~69일·70~139일·140일 이상 구간별 한도 내 실손 보상이며 6주 미만 특약이 없으면 4주 진단 합의금은 0원입니다(금감원 2024.8.27., 4주 진단·400만 원 합의 부지급 사례). 피해자 범위에서 부모·배우자·자녀가 제외되고 음주(측정거부 포함)·무면허·약물·도주·자가용 영업목적 운전은 면책이며, 운전자보험 2개 또는 자동차보험 법률비용지원 특약은 실제 쓴 돈까지 비례보상됩니다(소비자경보 제2023-5호). 벌금은 일반 2,000만 원·스쿨존 어린이 상해 최대 3,000만 원 한도이고 스쿨존 사망은 벌금형이 없어 지급할 벌금이 없습니다(특정범죄 가중처벌 등에 관한 법률 제5조의13).",
         rel=[55, 30, 10]),
    dict(num=71, src="71_실손보험료_9.2퍼센트_인상_갱신주기_할증_5세대전환_4가지함정.md", slug="indemnity-premium-2027-renewal-loading-switch", cat=2,
         desc="2027년 실손보험료 평균 9.2% 인상을 앞두고 내 보험료가 얼마나 오르는지 세대·갱신주기·할증·5세대 전환 기준으로 정리했습니다. 생·손보협회(2026.12.23.)는 2027년 평균 인상률을 약 9.2%로 산출했으며(2022년 14.2% 이후 5년 만에 최대, 1세대 8%대·2~4세대 9%대), 실제 인상률은 상품·갱신주기·연령·성별·보험사 손해율에 따라 달라 갱신 안내장에서 확인해야 합니다. 1세대 3~5년·2세대 1~3년·3·4세대 1년마다 갱신되어 1·2세대는 2027년 갱신 시 수년 치 인상분과 연령 상승분이 한꺼번에 반영될 수 있습니다. 4세대는 직전 1년 비급여 보험금에 따라 비급여 특약 보험료가 5등급으로 할인·할증(0원 -5% 내외, 100만 원 미만 유지, 100~150만 +100%, 150~300만 +200%, 300만 원 이상 +300%, 산정특례 질환·장기요양 1·2등급 제외, 매년 원점 재산정, 금융위 2024.6.7.)되며 5세대 특약2에도 같은 5등급과 2년 무청구 10% 할인이 적용됩니다. 5세대(2026.5.6.)는 특약1 중증(연 5,000만 원·입원 30%·통원 Max[30%, 3만 원], 상급종합·종합병원 입원 자기부담 연 500만 원 상한)과 특약2 비중증(연 1,000만 원·입원 50%·통원 Max[50%, 5만 원], 도수치료 등 근골격계 물리치료·체외충격파·비급여 주사 제외)로 나뉘고, 4세대 대비 약 30%·1·2세대 대비 50% 이상 보험료가 낮게 산출됐으며 2013년 3월 이전 초기 1·2세대는 2027년 5월 22일까지 전환 시 3년간 50% 할인이 있습니다. 무조건 전환하지 말고 세대·갱신주기·최근 1~2년 비급여 이용량·예정된 치료·감당 보험료를 비교하도록 안내했습니다.",
         rel=[35, 34, 12]),
    dict(num=72, src="72_구담보_vs_2대질환_순환계_주요치료비_3가지차이.md", slug="legacy-brain-heart-vs-circulatory-major-treatment", cat=3,
         desc="옛날 뇌출혈·급성심근경색·CI 담보와 최신 2대질환·순환계 주요치료비의 세 가지 차이를 정리했습니다. 뇌출혈 진단비는 I60~I62, 급성심근경색 진단비는 I21~I23만 담아 뇌경색(I63)·협심증(I20)이 별표 밖일 수 있고(금감원 분쟁조정 사례 2024.7.), CI는 '중대한 뇌졸중'의 신경학적 결손·'중대한 급성심근경색'의 흉통·심전도·심근효소 등 조건을 모두 보여야 합니다. 뇌졸중의 70~80%는 뇌경색이며(질병관리청), 2대질환 주요치료비는 뇌혈관 I60~I69와 허혈성심장 I20~I25 16개 코드 전체, 순환계 주요치료비는 부정맥 I47~I49·심부전 I50·대동맥류 I71·심근병증 I42 등으로 범위를 넓힌 상품이 많습니다. 진단비가 최초 1회 소멸하는 것과 달리 주요치료비는 진단 후 수술·혈전용해치료·종합병원 중환자실 치료를 받은 해마다 지급되며, 통합 연 1회 vs 치료별 각각, 혈전용해제(tPA·유로키나제만, 항응고제·항혈소판제·기계적 혈전제거술 제외)와 급여 혈전제거술 분리 여부, 최초 진단일 기준 10년형(연 1회·최대 10회) vs 100세 만기형, 1년 미만 최초 진단 50% 감액 등이 회사·상품마다 달라 약관 확인이 필요합니다(보험사 공시 약관·AIG 3N5플러스 2604·DB 2604·라이나 브레인케어·현대해상 2026.10 공시).",
         rel=[59, 49, 46]),
    dict(num=73, src="73_간병인일당_통합서비스_장기요양_3가지함정.md", slug="caregiver-allowance-integrated-nursing-three-traps", cat=6,
         desc="간병인 사용일당이 0원이 되는 세 가지 함정을 정리했습니다. 간호·간병통합서비스 병동에서는 약관이 통합서비스를 사용한 날 일반 간병인 사용일당을 지급하지 않으므로 별도의 간호·간병통합서비스 사용일당 특약이 필요하고(삼성화재 건강보험 THE FIT 4180(2610.1)·DB손해보험 1회 입원당 180일, 현대해상 일부 상품은 일반병동 30일·재활병동 60일), 요양병원은 전용 담보가 있어야 하며 요양원(노인의료복지시설)은 의료법상 의료기관이 아니어서 입원 간병인 사용일당의 지급 장소 요건을 채우지 못합니다. 간병인은 병원 소속, 사업자등록(국세청 업종코드 개인 간병 및 유사 서비스업·개인간병인), 직업안정법상 등록 업체를 통한 유상 간병인으로 한정되고 카드전표나 국세청 통보 현금영수증이 필요하며, 1일 사용금액 7만 원 미만은 가입금액 50%(현대해상은 8만 원 미만 50%), 1일 8시간 미만은 면책인 약관(삼성화재·메리츠·흥국 등)이 흔하고, 체증형은 5년마다 최초 가입금액의 10% 정액 할증·1회 입원당 180일 한도, 갱신형은 고령 구간 보험료 상승을 확인해야 합니다. 2026년 장기요양 재가급여 월 한도는 1등급 2,512,900원·2등급 2,331,200원·3등급 1,528,200원·4등급 1,409,700원·5등급 1,208,900원·인지지원등급 676,320원(본인 15%)이고, 시설급여는 1·2등급 원칙(3~5등급은 등급판정위원회 인정)으로 30일 총급여 1등급 2,792,100원(본인 558,420원)·2등급 2,590,200원(518,040원)·3~5등급 2,446,200원(489,240원)에 식대·간식비 등 비급여가 더해지며(보건복지부 고시 제2025-247호, 2026.1.1. 시행), 민간 치매·장기요양 담보는 1~2등급만 보는지 1~5등급·인지지원등급까지 보는지와 재가·시설급여지원금이 실제 급여 이용 달에 월 1회 지급되는 구조인지 확인해야 합니다.",
         rel=[48, 52, 46]),
    dict(num=74, src="74_상해보험_후유장해80vs3to100_통지의무_전동킥보드_3가지함정.md", slug="injury-disability-80-vs-3to100-notification-three-traps", cat=1,
         desc="상해보험에 들고도 후유장해 0원·보험금 삭감이 되는 세 가지 함정을 정리했습니다. 담보 이름의 '80% 이상'은 지급률 80% 이상일 때 가입금액을 최초 1회 정액으로 주는 구조여서(사지마비 100·두 눈 실명 100·두 팔·두 다리 잃음 100·두 귀 청력 완전 상실 80), 현행 장해분류표(2018.4.1. 시행)의 무릎 인공관절 20%·십자인대 파열 5~20%·추간판탈출증 신경장해 10~20%·척추체 압박률 40% 이상 30%·한 눈 교정시력 0.1 이하 15% 같은 3~30%대 장해는 0원입니다. 3~100% 담보는 지급률×가입금액으로 지급하고 1상지·1하지는 합산해도 60% 한도여서 한쪽 팔·다리만으로는 80%에 닿지 않습니다. 질병·상해보험 표준약관 제15조와 상법 제652조에 따라 직업·직무 변경, 무직→취직, 직업을 그만둠, 자가용→영업용 운전, 이륜자동차·원동기장치자전거(전동킥보드 등 개인형 이동장치 포함) 계속 사용은 지체 없이 보험사에 알려야 하며, 미통지 시 변경 전 요율÷변경 후 요율 비율로 보험금이 삭감되고(금감원 예: 변경 전 3만 원·변경 후 6만 원이면 1,000만 원에 500만 원, 위험과 무관한 사고는 전액 지급) 계약이 해지될 수 있습니다. 통지는 보험사 콜센터에 직접 해야 하나, 대법원 2022다238633은 같은 회사 여러 계약에서 설계사에게 알려 회사가 내부 문서화했다면 서면 아니어도 통지 효력이 있다고 봤고, 대법원 2024다289680·2025다214684는 약관 설명의무 위반에도 상법 제652조 해지는 가능하다고 판단했습니다. 개인형 이동장치는 시속 25km 이상에서 전동기가 작동하지 않고 차체 30kg 미만이고(도로교통법 제2조 제19호의2), 직업·직무·동호회·출퇴근용으로 주로 쓰면 통지 대상이며 이륜자동차 부담보 특약이 있으면 이륜차 사고는 면책(대법원 2020다291449)입니다.",
         rel=[64, 46, 49]),
    dict(num=75, src="75_자궁근종_하이푸_복강경_실손_수술비_3가지함정.md", slug="uterine-fibroid-hifu-laparoscopy-three-traps", cat=3,
         desc="자궁근종 하이푸·복강경 수술 뒤 실손·수술비가 0원이 되는 세 가지 함정을 정리했습니다. 자궁근종(D25)은 현행 실손 면책 목록에 없어 치료 목적 진료비는 실손 대상이고 MRI 유도 자궁근종·초음파 유도 자궁근종·자궁선근증은 신의료기술로 인정되지만, 하이푸는 절개 없는 비침습 시술이라 입원 필요성이 다툼이 됩니다. 서울중앙지방법원 2022가단5184708(2026.2.25. 선고·확정)은 하이푸 뒤 6시간 이상 체류했더라도 합병증 관찰·약물 투여·처치가 계속 필요할 정도의 실질적 입원 필요성이 없으면 입원비를 인정하지 않았고(청구 9,119만 원 중 A씨 통원 7만 5,000원만 인용), 금감원은 2025년 하이푸 실손보험금이 2,200억 원(전년 대비 46.0% 증가)으로 입원 필요성 분쟁이 많은 고액 비급여라고 밝혔습니다. 입원이 인정되지 않으면 통원 한도(1~3세대 회당 30만 원 내외, 4세대 회당 20만 원에서 3만 원과 30% 중 큰 금액 공제, 5세대 1일 20만 원에서 5만 원과 50% 중 큰 금액 공제)만 적용되고, 입원이 인정되면 2·3세대 80~90%(연 자기부담 200만 원 상한)·4세대 70%·5세대 50%(1회 300만·연 1,000만 원 한도)의 자기부담이 적용됩니다. 수술비는 복강경·단일공(로봇 포함)·개복 근종절제술과 난소낭종 절제술이 1~5종 52항 2종(1~7종·1~8종 표 2종), 질을 통한 자궁경 근종절제술이 53항 1종(1~7종 표 1종)이고 52·53항은 60일 이내 2회 이상 받으면 1회로 간주합니다. 하이푸는 관혈수술 분류표에 그대로 넣기 어려워 일부 상품(KB 5.10.10 Young 플러스 26.07 등)은 자궁근종·자궁선근증 고강도초음파집속술(HIFU) 치료비 전용 특약을 운영하며, 가입 전 근종 진단·치료 미고지 시 고지의무 분쟁이 생길 수 있어 가입 시기 약관을 확인해야 합니다.",
         rel=[49, 24, 46]),
]

TOTAL = len(P)

# ---------------------------------------------------------------- helpers

def esc(t):
    return html.escape(t, quote=True)


def clean_inline(t):
    t = t.replace("`", "")
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    # 맨 URL은 링크로
    t = re.sub(r"(https?://[^\s<]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', t)
    return t


def strip_heading(s):
    s = s.strip()
    s = re.sub(r"^\*\*", "", s)
    s = re.sub(r"\*\*$", "", s)
    s = s.lstrip("■").strip()
    return s


def is_heading(s):
    s = s.strip()
    if not s:
        return False
    if s.startswith("■"):
        return True
    if re.match(r"^\*\*■", s):
        return True
    return False


TAIL = ("## 태그", "■ 태그", "## 발행 메모", "[발행 메모]", "## 근거 메모",
        "## 발행 정보", "■ 발행 메모", "## 메모")


def read_source(path):
    raw = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    lines = raw.split("\n")
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    title = lines[i].strip().lstrip("#").strip()
    i += 1
    j = i
    while j < len(lines) and not lines[j].strip():
        j += 1
    if j < len(lines) and re.match(r"^(- 카테고리|- 이미지|- 영상|- 태그|> 아래는|\*\*발행)", lines[j].strip()):
        while j < len(lines) and lines[j].strip() != "---":
            j += 1
        i = j + 1
    body = lines[i:]
    cleaned = []
    for l in body:
        t = l.strip()
        if not t:
            cleaned.append("")
            continue
        if re.match(r"^\[(사진|영상|이미지|표)\]", t):
            continue
        if t.startswith("▶"):
            continue
        if re.search(r"https?://blog\.naver\.com/bbabing", t):
            continue
        m = re.match(r"^\*\*([^*■][^*]*)\*\*$", t)
        if m and len(m.group(1)) < 60:
            cleaned.append("■ " + m.group(1).strip())
            continue
        cleaned.append(l)
    body = cleaned
    for k, l in enumerate(body):
        if l.strip().startswith(TAIL):
            body = body[:k]
            break
    # 태그 수집
    tags = []
    m = re.search(r"태그[^\n]*:\s*(.+)", raw)
    if m:
        cand = m.group(1)
        tags = [x.strip().strip("`") for x in re.split(r"[,·]", cand) if x.strip() and "`" not in x][:14]
    hashed = re.findall(r"#([^\s#]{2,20})", raw)
    if hashed:
        tags = list(dict.fromkeys(hashed))[:14]
    return title, body, tags


def parse_table(rows):
    cells = []
    for r in rows:
        r = r.strip().strip("|")
        cells.append([c.strip() for c in r.split("|")])
    cells = [c for c in cells if not all(re.fullmatch(r":?-{2,}:?", x or "") for x in c)]
    if not cells:
        return [], []
    head, body = cells[0], cells[1:]
    return head, body


def parse_blocks(body):
    blocks = []
    i, n = 0, len(body)
    bullet = re.compile(r"^[·•]\s*")
    dash = re.compile(r"^-\s+")
    while i < n:
        s = body[i].strip()
        if not s:
            i += 1
            continue
        if is_heading(s):
            blocks.append(("h2", clean_inline(strip_heading(s))))
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < n and body[i].strip().startswith("|"):
                rows.append(body[i])
                i += 1
            head, rest = parse_table(rows)
            blocks.append(("table", (head, rest)))
            continue
        if bullet.match(s) or dash.match(s):
            items = []
            while i < n:
                t = body[i].strip()
                if bullet.match(t):
                    items.append(clean_inline(bullet.sub("", t)))
                    i += 1
                elif dash.match(t):
                    items.append(clean_inline(dash.sub("", t)))
                    i += 1
                elif not t:
                    k = i
                    while k < n and not body[k].strip():
                        k += 1
                    if k < n and (bullet.match(body[k].strip()) or dash.match(body[k].strip())):
                        i = k
                    else:
                        break
                else:
                    break
            blocks.append(("ul", items))
            continue
        if re.match(r"^(\d\)|\d\.)\s+\S", s) and len(s) < 46:
            blocks.append(("h3", clean_inline(re.sub(r"^(\d\)|\d\.)\s+", "", s))))
            i += 1
            continue
        buf = [s]
        i += 1
        while i < n:
            t = body[i].strip()
            if (not t) or is_heading(t) or t.startswith("|") or bullet.match(t) or dash.match(t):
                break
            if re.match(r"^(\d\)|\d\.)\s+\S", t) and len(t) < 46:
                break
            buf.append(t)
            i += 1
        blocks.append(("p", clean_inline(" ".join(buf))))
    return blocks


DROP_SECTIONS = ("1:1 고민 상담 안내", "함께 읽으면 좋은 글", "앞으로 이 블로그에 올릴 글",
                 "고민을 남기는 방법", "무료 상담 안내", "앞으로 이 블로그에")


def split_sections(blocks):
    intro, sections = [], []
    cur = None
    for kind, val in blocks:
        if kind == "h2":
            cur = {"title": val, "blocks": []}
            sections.append(cur)
        elif cur is None:
            intro.append((kind, val))
        else:
            cur["blocks"].append((kind, val))
    return intro, sections


DROP_LINES = {"함께 읽으면 좋은 글", "함께 읽기", "관련 글", "이전 글", "다음 글", "목차"}


def dedupe_p(blocks):
    out, seen = [], set()
    for kind, val in blocks:
        if kind == "p" and plain(val).strip() in DROP_LINES:
            continue
        if kind == "p":
            key = re.sub(r"<[^>]+>", "", val).strip()
            if key in seen:
                continue
            seen.add(key)
        out.append((kind, val))
    return out


def parse_faq(section):
    qa = []
    for kind, val in section["blocks"]:
        if kind != "p":
            continue
        text = re.sub(r"<[^>]+>", "", val)
        if " — " in text:
            q, a = text.split(" — ", 1)
            if len(q) < 90 and len(a) > 10:
                qa.append((q.strip(), a.strip()))
    return qa


def plain(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip()


def reading_time(text):
    n = len(plain(text))
    return max(3, round(n / 450))


# ---------------------------------------------------------------- layout

def head(title, desc, rel, canonical, extra_json="", keywords="", og_type="website", extra_head=""):
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(keywords)}">
<meta name="author" content="이관우 (이관우 플래너)">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
{verification_meta()}
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{esc(SITE_NAME)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE_URL}/assets/planner-leegwanu.jpg">
<meta property="og:image:alt" content="이관우 플래너 프로필 사진">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE_URL}/assets/planner-leegwanu.jpg">
<meta name="theme-color" content="#0F2942">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/site.css">
<link rel="alternate" type="text/plain" href="{BASE_URL}/llms.txt" title="LLM용 사이트 요약">
{ga_snippet()}
{extra_head}
{extra_json}
</head>"""


def header(rel, active=""):
    def cls(k):
        return ' class="is-active"' if active == k else ""
    return f"""<a class="skip-link" href="#main">본문으로 바로 가기</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{rel}index.html" aria-label="이관우 플래너 보장분석·보상청구 자료실 홈">
      <span class="brand-mark" aria-hidden="true">이관</span>
      <span class="brand-text">
        <span class="brand-name">이관우 플래너</span>
        <span class="brand-sub">보장분석 · 보상청구 자료실</span>
      </span>
    </a>
    <nav class="header-nav" aria-label="주요 메뉴">
      <a class="nav-blog" href="{rel}index.html#library"{cls("library")}>전체 글</a>
      <a href="{rel}topics/7-consult.html"{cls("consult")}>상담 안내</a>
      <a class="nav-cta" href="{rel}check.html">1분 누수 진단</a>
    </nav>
  </div>
</header>"""


def footer(rel):
    topics = "\n".join(
        f'        <li><a href="{rel}topics/{c["slug"]}.html">{esc(c["name"])}</a></li>'
        for c in CATS.values())
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <strong>이관우 플래너 · 보장분석·보상청구 자료실</strong>
        <p>이미 가입한 보험이 제 역할을 하는지, 사고와 수술 뒤에 빠짐없이 받을 수 있는지를 함께 확인하는 공간입니다.
        보험을 새로 권하기 위한 사이트가 아니라, 증권 한 장을 기준으로 좋은 점과 아쉬운 점을 짚는 자료실입니다.</p>
        <p>{esc(ORG)}<br>이관우 · 보험 설계·보상 상담</p>
      </div>
      <div>
        <strong>주제</strong>
        <ul>
{topics}
        </ul>
      </div>
      <div>
        <strong>채널 · 상담</strong>
        <ul>
          <li><a href="{rel}check.html">내 보험 누수 1분 셀프 진단</a></li>
          <li><a href="{KAKAO}" target="_blank" rel="noopener">익명 카카오톡 1분 무료 체크</a></li>
          <li><a href="{FORM}" target="_blank" rel="noopener">1분 무료 보장분석 신청서</a></li>
          <li><a href="{BLOG}" target="_blank" rel="noopener">네이버 블로그</a></li>
          <li><a href="{YOUTUBE}" target="_blank" rel="noopener">유튜브 @bbabing</a></li>
          <li><a href="{INSTA}" target="_blank" rel="noopener">인스타그램</a> · <a href="{THREADS}" target="_blank" rel="noopener">스레드</a> · <a href="{TIKTOK}" target="_blank" rel="noopener">틱톡</a></li>
        </ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>© 2026 이관우. 본 사이트의 글은 일반적인 정보 제공을 위한 것이며, 실제 보장 여부와 지급 금액은 가입한 상품의 약관과 인수 심사 결과에 따릅니다.</span>
      <span><a href="{rel}index.html">홈</a> · <a href="{BASE_URL}/sitemap.xml">사이트맵</a> · <a href="{BASE_URL}/llms.txt">LLM 요약</a></span>
    </div>
  </div>
</footer>
<button class="to-top" id="to-top" type="button" aria-label="맨 위로">↑</button>
<script src="{rel}assets/site.js" defer></script>"""


def video_card(v, rel=""):
    """유튜브 쇼츠 임베드 — 세로 9:16, 과하지 않게 중앙 카드형으로."""
    vid = v["id"]
    title = esc(v["title"])
    return (
        '<section class="video-card" aria-label="1\ubd84 \ud575\uc2ec \uc694\uc57d \uc601\uc0c1">'
        '<p class="video-eyebrow"><span class="dot" aria-hidden="true">\u25b6</span>'
        '1\ubd84 \ud575\uc2ec \uc694\uc57d \uc601\uc0c1</p>'
        f'<div class="video-frame"><iframe src="https://www.youtube.com/embed/{vid}?rel=0&amp;playsinline=1" '
        f'title="{title}" loading="lazy" '
        'allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
        'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'
        f'<p class="video-note"><strong>{title}</strong> \u2014 \uc601\uc0c1\uc73c\ub85c 1\ubd84 \ub9cc\uc5d0 \ud575\uc2ec\ub9cc '
        '\ud655\uc778\ud558\uace0, \uc790\uc138\ud55c \uae30\uc900\uacfc \uc608\uc678\ub294 \uc544\ub798 \ubcf8\ubb38\uc5d0\uc11c \ud655\uc778\ud558\uc138\uc694. '
        f'<a href="https://www.youtube.com/shorts/{vid}" target="_blank" rel="noopener">'
        '\uc720\ud29c\ube0c\uc5d0\uc11c \ubcf4\uae30</a></p>'
        '</section>'
    )


def figure_html(im, rel=""):
    """보조 이미지 — alt·figcaption 으로 검색엔진·AI·스크린리더가 내용을 읽게 한다."""
    w = im.get("w", 900)
    h = im.get("h", 1200)
    return (
        '<figure class="post-figure">'
        f'<a class="figure-zoom" href="{rel}assets/posts/{im["file"]}.jpg" target="_blank" rel="noopener">'
        f'<img src="{rel}assets/posts/{im["file"]}.jpg" alt="{esc(im["alt"])}" '
        f'width="{w}" height="{h}" loading="lazy" decoding="async"></a>'
        f'<figcaption>{esc(im["cap"])}' 
        f' <a class="fig-more" href="{rel}assets/posts/{im["file"]}.jpg" target="_blank" rel="noopener" '
        'aria-label="표 이미지를 원본 크기로 열기">크게 보기</a></figcaption>'
        '</figure>'
    )


def prepare_post_assets():
    """원본 이미지를 웹용(가로 최대 900px, JPEG q82)으로 assets/posts/ 에 둔다."""
    from PIL import Image
    outdir = os.path.join(ROOT, "assets", "posts")
    os.makedirs(outdir, exist_ok=True)
    for im in IMG_LIB.values():
        src = os.path.join(WORK, im["src"])
        dst = os.path.join(outdir, im["file"] + ".jpg")
        if (not os.path.exists(dst)) or os.path.getmtime(src) > os.path.getmtime(dst):
            img = Image.open(src).convert("RGB")
            w, h = img.size
            if w > 900:
                img = img.resize((900, max(1, round(h * 900 / w))), Image.LANCZOS)
            img.save(dst, "JPEG", quality=82, optimize=True, progressive=True)
        with Image.open(dst) as out:
            im["w"], im["h"] = out.size


def cta_block(rel="", title=None):
    t = title or "내 보험 누수 1분 셀프 진단하고 무료 점검표 받기"
    return f"""<aside class="cta-block" aria-label="내 보험 누수 1분 셀프 진단 안내">
  <p class="kicker">무료 · 가입 권유 없음 · 1분 진단</p>
  <h2>{esc(t)}</h2>
  <p>실손 세대, 갱신형 비중, 진단비 중복·공백, 검진 이력, 수술·입원 특약 — 5문항만 고르면 지금 확인할 점검 포인트가 바로 나옵니다.
  원하시면 증권 사진 1장으로 새는 돈과 비어 있는 보장을 정리한 점검표를 받아보세요. 상담은 무료입니다.</p>
  <div class="cta-actions">
    <a class="btn btn-primary" href="{rel}check.html">1분 셀프 진단 시작</a>
    <a class="btn btn-ghost" href="{FORM}" target="_blank" rel="noopener">무료 점검표 받기 (1분 폼)</a>
    <a class="btn btn-ghost" href="{KAKAO}" target="_blank" rel="noopener">익명 카톡으로 바로 물어보기</a>
  </div>
  <p class="cta-note">보내주신 정보는 상담 목적으로만 사용하고, 제3자에게 제공하지 않습니다.</p>
</aside>"""


def cta_inline(rel="../"):
    return f"""<div class="cta-inline">
  <p><strong>내 증권은 어디가 새고 있을까요?</strong> 5문항만 고르면 점검 포인트가 바로 나옵니다. 개인정보 입력은 없습니다.</p>
  <div class="cta-inline-actions">
    <a class="btn btn-primary btn-sm" href="{rel}check.html">내 보험 누수 1분 셀프 진단</a>
    <a class="btn btn-ghost btn-sm" href="{KAKAO}" target="_blank" rel="noopener">익명 카톡 1분 체크</a>
  </div>
</div>"""


def cta_mid(rel="../"):
    return f"""<aside class="cta-mid" aria-label="내 보험 누수 1분 셀프 진단">
  <p class="kicker">여기까지 읽고 내 증권이 궁금해졌다면</p>
  <h2>내 보험 누수 1분 셀프 진단</h2>
  <p>실손 세대·갱신형 비중·진단비 공백·검진 이력·수술 특약까지 5문항. 고르는 즉시 지금 확인할 점검 포인트가 나오고,
  그 아래에서 증권 사진 1장으로 무료 점검표를 받을 수 있습니다. 가입 권유는 하지 않습니다.</p>
  <div class="cta-actions">
    <a class="btn btn-primary" href="{rel}check.html">1분 셀프 진단 바로 하기</a>
    <a class="btn btn-ghost" href="{FORM}" target="_blank" rel="noopener">무료 점검표 받기 (1분 폼)</a>
    <a class="btn btn-ghost" href="{KAKAO}" target="_blank" rel="noopener">증권 사진 1장 익명으로 물어보기</a>
  </div>
</aside>"""


def cta_photo(rel="../"):
    return f"""<aside class="cta-mid" aria-label="증권 사진 1장으로 확인하기">
  <p class="kicker">내 증권으로는 얼마가 나올까요?</p>
  <h2>증권 사진 1장 보내면, 이 글 기준으로 봐드립니다</h2>
  <p>같은 시술·같은 진단도 증권에 어떤 담보가 있느냐로 갈립니다. 보험사 앱 '내 보험' 캡처 1장을
  익명 오픈채팅으로 보내주시면 받을 수 있는 담보가 있는지 먼저 봐드립니다.
  이름·전화번호 안 밝혀도 되고, 가입 권유는 하지 않습니다.</p>
  <div class="cta-actions">
    <a class="btn btn-primary" href="{KAKAO}" target="_blank" rel="noopener">익명으로 물어보기</a>
    <a class="btn btn-ghost" href="{rel}check.html">1분 셀프진단 먼저 하기</a>
  </div>
</aside>"""


def cta_sticky(rel="../"):
    return f"""<nav class="cta-sticky" aria-label="빠른 상담 연결">
  <a class="cta-sticky-kakao" href="{KAKAO}" target="_blank" rel="noopener">증권 사진 1장 · 익명 문의</a>
  <a class="cta-sticky-check" href="{rel}check.html">1분 셀프진단</a>
</nav>"""


def author_box(rel):
    return f"""<div class="author-box">
  <img src="{rel}assets/planner-leegwanu.jpg" alt="이관우 플래너 프로필 사진" width="56" height="56" loading="lazy">
  <div>
    <strong>글쓴이 · 이관우 플래너</strong>
    <span>보험 설계·보상 상담 · {esc(ORG)}<br>증권 한 장을 기준으로 보장의 빈 곳과 새는 돈을 짚는 글을 씁니다.</span>
    <span class="links"><a href="{rel}topics/7-consult.html">상담 안내</a> · <a href="{BLOG}" target="_blank" rel="noopener">네이버 블로그</a></span>
  </div>
</div>"""


def json_script(obj):
    payload = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">{payload}</script>'


AUTHOR_REF = {"@type": "Person", "name": "이관우", "alternateName": "이관우 플래너",
              "jobTitle": "보험 설계·보상 상담", "url": BASE_URL + "/",
              "image": BASE_URL + "/assets/planner-leegwanu.jpg"}


FAQ_EXTRA = {
 1: [("보장분석 상담은 어떻게 진행되고 비용이 있나요?",
      "증권 사진이나 보장분석 자료를 보내주시면 20~30분 통화(또는 카카오톡·문자)로 궁금한 점을 확인하고, 현재 보장의 좋은 점과 아쉬운 점, 조정할 부분을 정리해 드립니다. 상담 비용은 받지 않습니다."),
     ("무리한 가입 권유는 없나요?",
      "지금 가지고 계신 증권을 기준으로 좋은 점과 아쉬운 점만 짚어 드립니다. 보장이 충분하면 충분하다고 말씀드리고, 해지보다 조정이 나은 경우에는 조정 쪽을 안내합니다."),
     ("보내준 개인정보는 어떻게 처리하나요?",
      "이름·연락처·증권 정보는 상담 목적으로만 사용하고 제3자에게 제공하거나 마케팅 문자를 보내는 데 쓰지 않습니다. 상담이 끝나면 1년 뒤 폐기하며, 원하시면 언제든 삭제를 요청하실 수 있습니다.")],
 2: [("갱신형 보험료는 왜 계속 오르나요?",
      "갱신형은 보통 10년·20년마다 보험료를 다시 계산합니다. 갱신 시점에 나이가 올라가 있고 그동안의 위험률도 반영되기 때문에, 같은 보장이라도 보험료가 오릅니다. 지금 내는 보험료가 만기까지 유지된다고 생각하면 나중에 부담이 커질 수 있습니다."),
     ("수술비와 진단비는 무엇을 보고 확인해야 하나요?",
      "금액만 보면 부족합니다. 같은 이름의 특약이라도 약관의 수술 정의와 지급 대상 질병이 다르기 때문에, 특약 이름·가입금액과 함께 지급 사유(질병·상해 구분)를 같이 확인하셔야 합니다."),
     ("실손보험이 몇 세대인지 어떻게 알 수 있나요?",
      "증권의 최초 가입일로 갈립니다. 1세대는 2009년 9월 이전, 2세대는 2009년 10월~2017년 3월 가입이 기준입니다. 같은 보장이 두 개 이상 겹쳐 있으면 보험료를 줄일 여지가 있으니 중복 여부도 함께 보십시오.")],
 3: [("수술 전에 보험사에 미리 알리면 무엇이 좋은가요?",
      "입원 예정일과 병명, 수술명을 미리 알려두면 필요한 서류와 예상 보장 범위를 안내받을 수 있습니다. 사후에 몰아서 청구하는 것보다 누락이 줄어듭니다."),
     ("퇴원할 때 꼭 챙겨야 하는 서류는 무엇인가요?",
      "진료비 계산서·영수증, 진료비 세부산정내역서, 수술명과 질병분류코드가 적힌 진단서, 수술기록지, 입퇴원확인서입니다. 실손과 정액형 담보(수술비·입원일당)는 요구하는 서류가 다르므로 특약별로 확인하십시오.")],
 4: [("보험료를 더 내면 보험금도 더 나오나요?",
      "보험금은 낸 보험료의 크기로 정해지지 않습니다. 약관의 수술 정의, 상해인지 질병인지, 가입 시기(면책·감액), 그리고 어떤 특약을 갖고 있는지로 정해집니다."),
     ("같은 수술인데 금액이 크게 다른 이유는 무엇인가요?",
      "수술비 특약의 종류가 다르기 때문입니다. 질병수술비는 1회당 정해진 금액, 종수술비는 1~5종 분류에 따라 차등, 특정질병수술비는 정해진 질병의 수술만 지급합니다. 종수술 분류표에서 내 수술이 몇 종인지가 금액을 가릅니다."),
     ("청구하지 않은 특약이 있다는데 사실인가요?",
      "흔합니다. 실손만 청구하고 수술비·입원일당·진단비를 따로 청구하지 않는 경우가 많습니다. 지급 내역서에서 특약별 청구 여부를 확인해 보십시오.")],
 5: [("재난배상책임보험은 꼭 들어야 하나요?",
      "법정 의무보험입니다. 「재난 및 안전관리 기본법」에 따라 화재·붕괴·폭발 사고로 다른 사람이 다치거나 재산 피해를 입었을 때 보상하기 위해 가입해야 합니다. 미가입 시 과태료가 나오고, 사고가 나면 배상은 개인이 지게 됩니다."),
     ("어디까지가 가입 대상인가요?",
      "업종과 층, 바닥면적으로 갈립니다. 1층 일반·휴게음식점 중 영업장 바닥면적 100㎡ 이상, 숙박업, 주유소, 장례식장, 15층 이하 의무관리대상 공동주택 등이 대상입니다. 음식점·숙박업 등은 영업 허가·등록·신고 완료일부터 30일 이내에 가입해야 합니다."),
     ("만기일을 놓치면 어떻게 되나요?",
      "만기일부터 보장이 끊긴 상태로 영업하게 됩니다. 1년짜리로 가입해 두고 갱신을 놓치는 경우가 많으므로, 보험 유효기간 만료일 전에 재가입 여부를 확인하셔야 합니다.")],
 6: [("도수치료는 몇 회까지 실손으로 받을 수 있나요?",
      "세대와 특약에 따라 다릅니다. 1·2세대는 횟수보다 한도가 문제이고, 3세대는 특약 이름을, 4세대는 일정 횟수마다 치료 효과를 보여주는 서류를 요구하는 경우가 많습니다. 2026년 7월부터 도수치료가 관리급여로 바뀌어 계산이 달라졌습니다."),
     ("청구가 거절되는 지점은 어디인가요?",
      "치료 필요성과 효과를 확인할 수 있는 서류가 부족할 때, 그리고 내 특약에서 도수치료·체외충격파가 빠져 있을 때입니다. 병원에서 '실비 되니까 부담 없이 받으라'는 말만 듣고 청구하면 깎이는 경우가 많습니다.")],
 7: [("가족 일상생활배상책임보험은 무엇을 보상하나요?",
      "내 집 수리비가 아니라, 내가 남에게 입힌 손해를 법률상 물어줘야 할 때 그 돈을 대신 내주는 배상책임보험입니다. 아랫집 누수, 아이가 남의 자전거·휴대폰을 망가뜨린 사고가 대표적입니다."),
     ("자기부담금은 얼마인가요?",
      "가입 시기로 갈립니다. 2020년 4월이 기준선이어서, 그 이후 조건으로 가입한 계약은 자기부담금 0원인 상품이 많습니다. 사고를 접수하고 나서 자기부담금이 빠지는 것을 뒤늦게 아는 경우가 있으니 증권에서 먼저 확인하십시오."),
     ("여러 보험에 중복 가입하면 두 배로 받나요?",
      "배상책임은 실제 손해액을 기준으로 하므로 중복 가입해도 보험금이 두 배가 되지 않습니다. 대신 한 계약의 한도가 부족할 때 다른 계약이 보완하는 구조입니다.")],
 8: [("암 진단비와 암 주요치료비는 무엇이 다른가요?",
      "진단비는 암으로 진단 확정되면 가입금액을 한 번 지급합니다. 주요치료비는 암수술·항암약물·항암방사선 같은 주요치료를 받을 때마다, 보통 연 1회씩 반복 지급됩니다. 진단비가 '치료 시작 자금'이라면 주요치료비는 반복되는 치료비를 받치는 담보입니다."),
     ("비례형과 정액형 중 무엇을 들어야 하나요?",
      "비례형은 2024년 11월에 판매가 중단되어, 지금 새로 가입할 수 있는 것은 정액형입니다. 정액형은 치료비가 얼마 들었든 약정 금액을 지급하므로, 비교할 때는 연간·회당 한도와 지급 대상 치료 범위를 보셔야 합니다.")],
 9: [("뇌혈관·허혈성심장질환 진단비만 있으면 충분한가요?",
      "진단비는 한 번 지급되고 끝입니다. 뇌와 심장은 재발과 재활이 반복되는 질환이라, 치료를 받을 때마다 나오는 순환계 주요치료비 같은 담보가 함께 있어야 실제 지출을 받쳐 줍니다."),
     ("부정맥이나 심부전도 허혈성심장질환 진단비가 나오나요?",
      "대부분 나오지 않습니다. 허혈성심장질환은 협심증·급성심근경색처럼 관상동맥이 좁아지거나 막힌 경우를 말하고, 부정맥과 심부전은 분류가 다릅니다. 증권의 지급 대상 질병 목록을 확인하셔야 합니다."),
     ("산정특례 30일은 왜 문제가 되나요?",
      "산정특례 등록 기준과 보험 약관의 지급 기준이 같지 않기 때문입니다. 등록일이나 진단 확정일 중 어느 시점을 기준으로 보는지에 따라 지급 여부가 갈릴 수 있어, 진단서와 등록일자를 함께 확인해야 합니다.")],
 10: [("2026년부터 변호사선임비용은 어떻게 달라졌나요?",
      "2026년 1월 이후 신규 계약은 변호사 비용의 50%를 가입자가 부담하고, 1심·2심·3심 한도가 각각 500만 원으로 나뉩니다. 개정 전에 가입한 계약은 가입 당시 약관이 그대로 남습니다."),
     ("기존 운전자보험을 해지하고 갈아타도 되나요?",
      "확인 없이 해지하면 같은 사고에 받는 돈이 줄어들 수 있습니다. 개정 전 계약은 변호사비 보장이 더 두터운 경우가 많아, 새 상품의 보험료 절감액과 보장 차이를 함께 계산한 뒤 결정하셔야 합니다."),
     ("교통사고처리지원금 2억은 언제 나오나요?",
      "가입금액이 2억이어도 실제 지급액과 가입금액 중 작은 쪽까지만 나오는 실손 구조입니다. 형사합의금을 실제로 지급하고 그 사실이 서류로 확인되어야 하며, 약관이 정한 상해 급수와 사고 유형 요건도 함께 충족해야 합니다.")],
 11: [("간병인 사용일당과 지원일당은 무엇이 다른가요?",
      "이름만 비슷한 다른 특약입니다. 사용일당은 간병인을 실제로 고용해 지출한 비용을 기준으로 하고, 지원일당은 요양보호 서비스를 받은 사실을 기준으로 합니다. 같은 사고라도 어느 특약에 가입했는지에 따라 지급액이 달라집니다."),
     ("요양병원에 입원하면 왜 지급액이 줄어드나요?",
      "사용일당 특약은 일반병원 기준으로 설계된 경우가 많아, 요양병원에서는 하루 15~20만 원이 5~6만 원 수준으로 떨어지는 감액 조항이 붙는 경우가 흔합니다. 180일 한도나 8시간 조건도 함께 확인하셔야 합니다."),
     ("요양원에 계시면 간병인보험에서 받을 수 있나요?",
      "대부분 받기 어렵습니다. 요양원은 의료기관이 아니라 생활시설이어서 간병인보험의 지급 대상이 되지 않는 경우가 많고, 노인장기요양등급과 치매 특약으로 따로 접근해야 합니다.")],
 12: [("5세대로 갈아타면 3년 뒤 보험료는 어떻게 되나요?",
      "전환 할인은 정해진 기간만 적용됩니다. 3년 반값이 끝나면 5세대 정상 보험료를 내게 되고, 그 금액은 지금 내는 1·2세대 보험료와 다를 수 있습니다. 전환 전에 할인 종료 후 보험료를 함께 확인하셔야 합니다."),
     ("선택형 할인특약은 무엇을 빼는 건가요?",
      "기존 1·2세대를 유지하면서 도수치료·비급여 주사처럼 고른 항목을 보장에서 빼고 보험료를 깎는 방식입니다. 전환과 달리 계약 세대가 바뀌지 않습니다."),
     ("전환 신청 전에 특약을 정리하면 어떻게 되나요?",
      "전환 신청 전 일정 기간 안에 같은 증권의 다른 특약을 감액하거나 해지하면 할인 자체가 적용되지 않을 수 있습니다. 특약 정리는 전환 여부를 정한 뒤 순서를 확인하고 진행하셔야 합니다.")],
 13: [("실손24로 청구하면 병원 서류를 안 떼도 되나요?",
      "자동 전송되는 서류는 진료비 계산서·영수증, 진료비 세부산정내역서, 처방전 세 가지입니다. 이 세 가지로 설명되는 실손 청구는 앱에서 끝낼 수 있습니다."),
     ("수술비나 진단비도 실손24로 청구할 수 있나요?",
      "되지 않습니다. 수술비·입원일당·암·뇌·심장 진단비 같은 정액형 담보는 병원에서 서류를 직접 떼야 하고, 실손과 요구 서류가 다릅니다."),
     ("진단서 발급비도 실손으로 돌려받을 수 있나요?",
      "진단서 발급비는 실손 보상 대상이 아닙니다. 3만 원 초과 10만 원 이하 통원 청구는 질병분류코드가 적힌 처방전으로 진단서를 대체할 수 있고, 이 처방전은 무료입니다.")],
 14: [("325·355·3.10.5는 무슨 뜻인가요?",
      "세 자리 숫자는 고지 기간을 뜻합니다. 첫 3은 최근 3개월, 가운데 숫자는 입원·수술이 없었던 기간(1~10년), 끝의 5는 최근 5년입니다. 가운데 숫자가 클수록 심사 조건은 빡빡해지고 보험료는 낮아집니다."),
     ("고혈압·당뇨 약만 먹고 있으면 어떤 상품이 유리한가요?",
      "입원·수술 이력이 없다면 325가 유일한 답은 아닙니다. 3.10.5 초경증형, 특약별 복합심사, 무사고 계약전환 같은 방법으로 같은 보장을 더 낮은 보험료로 가져가는 길이 있습니다."),
     ("대장용종 제거나 건강검진 재검도 고지해야 하나요?",
      "간편심사 상품에서도 고지 대상이 되는 경우가 많습니다. 다만 추적관찰 목적의 혈액검사나 임상시험 참여로 인한 입원처럼 고지 대상이 아니라고 본 분쟁조정 사례도 있으니, 질문표 문구를 기준으로 판단하셔야 합니다.")],
 15: [("상가 화재보험에 배상책임 특약이 있으면 의무보험은 안 들어도 되나요?",
      "그렇지 않습니다. 화재보험(재물보험)은 내 건물·집기 손해를 보상하는 보험이고, 의무보험은 손님·이웃에게 입힌 손해를 보상하는 보험입니다. 영업배상책임 특약을 넣었어도 법정 의무보험을 대신하지 못합니다."),
     ("재난배상과 다중이용업소 화재배상 중 어느 쪽을 들어야 하나요?",
      "업종과 층, 바닥면적으로 갈립니다. 같은 음식점이라도 1층 100㎡ 이상이면 재난배상책임, 2층 이상 100㎡ 이상이나 지하 66㎡ 이상이면 다중이용업소 화재배상 대상이 됩니다."),
     ("의무보험을 다 들면 사업장 사고는 다 보상되나요?",
      "아닙니다. 손님이 매장에서 미끄러진 사고, 내 매장 화재로 건물주 건물이 탄 경우, 식중독, 직원 재해는 의무보험으로 처리되지 않습니다. 이 네 가지가 증권에서 가장 자주 비는 부분입니다.")],
 16: [("건강검진으로 받은 대장용종 제거도 실손 청구가 되나요?",
      "용종 제거분은 실손 보상 대상입니다. 다만 검진 패키지 검사비, 장정결제, 제증명 수수료는 빠지므로 영수증이 아니라 진료비 세부산정내역서로 항목을 갈라서 봐야 합니다."),
     ("실손 외에 또 받을 수 있는 보장이 있나요?",
      "질병수술비·1~5종 수술비·양성종양 수술비는 실손과 별개로 지급됩니다. 다만 특약 이름에 '대장용종 제외'가 적혀 있으면 그 담보에서는 지급되지 않습니다."),
     ("조직검사 결과가 왜 중요한가요?",
      "결과에 따라 지급되는 담보가 달라지기 때문입니다. 선종으로 끝나면 수술비까지, 상피내암(제자리암)이면 유사암 진단비, 악성이면 일반암 진단비로 이어집니다. 결과지는 원본으로 떼 두시는 것이 좋습니다.")],
 17: [("도수치료 48회는 누구나 받을 수 있나요?",
      "아닙니다. 연간 인정 횟수를 다 채운 사람이 새로 수술을 받거나 골절을 당해 추가 치료가 필요할 때, 인정 횟수를 처음부터 다시 계산해 주는 제도입니다. 기존 24회에 24회가 더 붙는 구조입니다."),
     ("횟수가 늘면 본인 부담은 줄어드나요?",
      "줄지 않습니다. 1회 43,850원과 본인부담 95%는 그대로여서, 48회를 다 채우면 한 해 200만 원 가까이 본인이 부담하게 됩니다."),
     ("도수치료는 실손에서 급여인가요, 비급여인가요?",
      "2026년 7월 1일부터 관리급여입니다. 5세대 실손의 통원 도수치료는 이 구조에서 돌려받는 몫이 거의 없고, 1~4세대는 각자의 급여 보상 규칙을 따릅니다.")],
 18: [("실손을 받았는데 수술비도 따로 받을 수 있나요?",
      "받을 수 있습니다. 실손은 쓴 돈을 돌려주는 보상이고, 수술비는 약속한 금액을 주는 정액 담보입니다. 중복이 아니라 원래 그렇게 설계된 구조입니다."),
     ("큰 수술에서 금액을 만드는 특약은 무엇인가요?",
      "질병수술비보다 1~5종 종수술비와 N대 수술비입니다. 질병수술비는 폭이 넓은 대신 금액이 작고, 종수술비·N대 수술비는 수술 종류와 횟수에 따라 금액이 커집니다."),
     ("수술로 인정되지 않는 시술도 있나요?",
      "있습니다. 생검, 흡인, 천자, 신경차단 등은 약관에서 수술로 인정되지 않아 세 특약 모두 0원이 될 수 있습니다. 지급 여부가 여기서 절반으로 갈립니다.")],
 19: [("30세 만기와 100세 만기는 무엇이 다른가요?",
      "만기까지 보장이 유지되는 기간이 다릅니다. 100세 만기는 같은 암 진단비라도 보험료가 30세 만기의 27배 수준까지 올라가고, 골절·응급실처럼 다치는 보장은 2~3배에서 멈춥니다. 그래서 담보별로 만기를 다르게 가져가는 혼합설계를 씁니다."),
     ("만 15세가 왜 기준이 되나요?",
      "어린이보험에 가입할 수 있는 마지막 나이이면서, 15세 미만 가입자에게만 적용되는 조건이 사라지는 나이입니다. 아이가 아픈 기록이 쌓이기 전에 정리해야 하는 이유가 여기에 있습니다."),
     ("혼합설계는 어떻게 구성하나요?",
      "암·뇌·심장 진단비는 길게, 골절·화상·응급실은 30세까지 두는 식입니다. 만기를 늘릴 때 오르는 폭이 담보마다 다르기 때문에, 오르는 폭이 큰 담보부터 길게 가져가는 것이 일반적입니다.")],
 20: [("실손형으로 바뀌면 기존 계약도 달라지나요?",
      "이번 개편은 새로 가입하는 계약의 이야기입니다. 이미 정액형으로 가입한 계약은 계약 당시 약정한 보험금을 받을 권리가 있어 지급방식을 일방적으로 바꾸기 어렵습니다."),
     ("기존 가입자는 지금 무엇을 확인해야 하나요?",
      "갈아타는 것이 아니라 내 증권에 붙은 요양병원 감액, 180일 한도, 8시간 조건을 확인하는 것입니다. 이 세 줄이 실제 수령액의 절반을 정합니다."),
     ("새로 가입할 때는 무엇을 봐야 하나요?",
      "막차 마케팅보다 지출 증빙 요건부터 보셔야 합니다. 실손형이 되면 보험금의 기준이 가입금액이 아니라 내가 실제로 낸 영수증이 되기 때문입니다.")],
 21: [("산재보험을 들었는데 왜 사업주 배상이 남나요?",
      "산재보험에는 위자료가 없고, 휴업급여도 평균임금의 70%까지만 나옵니다. 이 차이만으로도 사업주가 추가로 질 수 있는 배상액이 수천만 원 단위로 벌어집니다."),
     ("근재보험·단체상해보험·영업배상은 어떻게 다른가요?",
      "근재보험(사용자배상책임)은 직원 재해의 초과 배상을, 단체상해보험은 직원 복지를, 영업배상책임은 손님 쪽 손해를 담당합니다. 세 가지는 서로를 대신하지 못합니다."),
     ("근재보험은 가입만 하면 끝인가요?",
      "아닙니다. 하도급 근로자가 빠져 있는지, 공사기간이 연장됐는데 계약에 반영되지 않았는지, 합의서 문구를 어떻게 썼는지에서 실제 지급이 갈립니다.")],
}


# ---------------------------------------------------------------- build posts

def build_post(p):
    src = os.path.join(CONTENT_DIR, p["src"]) if p["num"] >= 33 else os.path.join(DRAFT_DIR, p["src"])
    title, body, tags = read_source(src)
    p["title"] = plain(title)
    p["th"] = esc(plain(title))
    p["tags"] = tags
    p["date"] = datetime.date.fromtimestamp(os.path.getmtime(src)).isoformat()
    blocks = parse_blocks(body)
    intro, sections = split_sections(blocks)
    kept = []
    for s in sections:
        if any(k in plain(s["title"]) for k in DROP_SECTIONS):
            continue
        s["blocks"] = dedupe_p(s["blocks"])
        if not s["blocks"]:
            continue
        kept.append(s)
    p["sections"] = kept

    # 소개 문단: ※ 로 시작하는 고지 문장 분리
    lead = []
    notes = []
    for kind, val in intro:
        if kind == "p" and plain(val).startswith("※"):
            notes.append(val)
        else:
            lead.append((kind, val))
    p["intro"] = lead
    p["intro_notes"] = notes

    p["faq"] = []
    for s in kept:
        ht = plain(s["title"])
        if ("자주" in ht and "질문" in ht) or "FAQ" in ht or "Q&A" in ht:
            p["faq"] = parse_faq(s)
            break
    if not p["faq"]:
        p["faq"] = FAQ_EXTRA.get(p["num"], [])

    p["url"] = f"{BASE_URL}/posts/{p['num']:02d}-{p['slug']}.html"
    p["path"] = f"posts/{p['num']:02d}-{p['slug']}.html"
    p["rt"] = reading_time(" ".join(plain(v if isinstance(v, str) else "")
                                   for k, v in blocks if k == "p"))
    p["h2s"] = [plain(s["title"]) for s in kept]

    first = plain(lead[0][1]) if lead else p["desc"]
    p["lead_text"] = first

    if not p.get("tags"):
        words = [CATS[p["cat"]]["short"], "보장분석", "이관우 플래너"]
        p["tags"] = words

    # 폴더 출력
    outdir = os.path.join(ROOT, "posts")
    os.makedirs(outdir, exist_ok=True)

    rel = "../"
    filename = f"{p['num']:02d}-{p['slug']}.html"

    toc_items = []
    for idx, s in enumerate(kept, start=1):
        toc_items.append(f'<li><a href="#s{idx}">{s["title"]}</a></li>')
    toc = ""
    if len(kept) >= 3:
        toc = f'<nav class="toc" aria-label="이 글의 목차"><h2>이 글의 목차</h2><ol>{"".join(toc_items)}</ol></nav>'

    media = POST_MEDIA.get(p["num"], {})
    p["media"] = media
    fig_after = {}
    ph_files = set()
    for s in kept:
        for kind, val in s["blocks"]:
            m = PH_RE.match(val.strip()) if kind == "p" else None
            info = ph_image(m.group(1)) if m else None
            if info:
                ph_files.add(info["file"])
    for im in media.get("images", []):
        if im.get("hero") or im["file"] in ph_files:
            continue
        anchor = im.get("after", "")
        target = None
        for i, s in enumerate(kept, start=1):
            if anchor and anchor in s["title"]:
                target = i
                break
        if target is None:
            target = min(len(kept), max(1, round(len(kept) * 0.6))) if kept else 0
        fig_after.setdefault(target, []).append(im)

    body_html = []
    rendered_files = set()

    def placeholder(val):
        """원고의 `![이름](images/파일)` 자리 표시 → 그림. 아니면 None."""
        m = PH_RE.match(val.strip())
        if not m:
            return None
        info = ph_image(m.group(1))
        if info is None or info["file"] in rendered_files:
            return ""
        rendered_files.add(info["file"])
        return figure_html(info, rel)

    for kind, val in lead:
        if kind == "p":
            ph = placeholder(val)
            if ph is not None:
                if ph:
                    body_html.append(ph)
                continue
            cls = ' class="lead"' if kind == "p" and val == lead[0][1] and lead[0][0] == "p" else ""
            if cls:
                body_html.append(f'<p class="lead">{val}</p>')
            else:
                body_html.append(f"<p>{val}</p>")
        elif kind == "ul":
            body_html.append('<ul class="plain">' + "".join(f"<li>{x}</li>" for x in val) + "</ul>")
        else:
            body_html.append(f"<p>{val}</p>")

    faq_rendered = False
    total_sections = len(kept)
    hero_html = "".join(figure_html(im, rel) for im in media.get("images", []) if im.get("hero"))
    rendered_files.update(im["file"] for im in media.get("images", []) if im.get("hero"))
    video_html = video_card(media["video"], rel) if media.get("video") else ""
    if hero_html:
        body_html.append(hero_html)
    if video_html:
        body_html.append(video_html)
    mid_at = max(2, total_sections // 2)
    for idx, s in enumerate(kept, start=1):
        head_txt = s["title"]
        cls = ""
        if "이 글에서 꼭 챙겨야 할" in head_txt:
            cls = ' class="highlight"'
        if p["faq"] and (("자주" in plain(head_txt) and "질문" in plain(head_txt)) or "FAQ" in plain(head_txt)):
            parts = [f'<section id="s{idx}" class="faq">', f"<h2>{head_txt}</h2>"]
            for q, a in p["faq"]:
                parts.append(f"<details><summary>{esc(q)}</summary>"
                             f'<div class="answer"><p>{esc(a)}</p></div></details>')
            parts.append("</section>")
            body_html.append("".join(parts))
            faq_rendered = True
        else:
            chunk = [f'<section id="s{idx}"{cls}>', f"<h2>{head_txt}</h2>"]
            for kind, val in s["blocks"]:
                if kind == "p":
                    ph = placeholder(val)
                    if ph is not None:
                        if ph:
                            chunk.append(ph)
                        continue
                    if plain(val).startswith("※"):
                        chunk.append(f'<div class="disclaimer">{val}</div>')
                    else:
                        chunk.append(f"<p>{val}</p>")
                elif kind == "ul":
                    chunk.append('<ul class="plain">' + "".join(f"<li>{x}</li>" for x in val) + "</ul>")
                elif kind == "h3":
                    chunk.append(f"<h3>{val}</h3>")
                elif kind == "table":
                    hd, rest = val
                    t = ['<div class="table-scroll"><table><thead><tr>']
                    t += [f"<th scope=\"col\">{esc(c)}</th>" for c in hd]
                    t.append("</tr></thead><tbody>")
                    for row in rest:
                        t.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>")
                    t.append("</tbody></table></div>")
                    chunk.append("".join(t))
            chunk.append("</section>")
            body_html.append("".join(chunk))
        if fig_after.get(idx):
            body_html.append("".join(
                figure_html(im, rel) for im in fig_after[idx]
                if im["file"] not in rendered_files))
        if idx == mid_at:
            rel_posts = [by_num(r) for r in p["rel"][:2] if by_num(r)]
            if rel_posts:
                items = "".join(
                    f'<li><a href="{q["path"].split("/")[-1]}"><span class="arrow" aria-hidden="true">→</span>'
                    f'<span>{q["title"]}</span></a></li>' for q in rel_posts)
                body_html.append(
                    f'<aside class="related-inline"><h2>이 글과 함께 읽으면 좋은 글</h2><ul>{items}</ul></aside>')
            body_html.append(cta_mid(rel))

    if p["faq"] and not faq_rendered:
        parts = ['<section class="faq">', "<h2>상담에서 자주 받는 질문</h2>"]
        for q, a in p["faq"]:
            parts.append(f"<details><summary>{esc(q)}</summary>"
                         f'<div class="answer"><p>{esc(a)}</p></div></details>')
        parts.append("</section>")
        body_html.append("".join(parts))

    notes_html = "".join(f'<div class="disclaimer">{n}</div>' for n in notes) or (
        '<div class="disclaimer">이 글은 일반적인 정보 제공을 위한 글입니다. 보장 범위·지급 한도·자기부담금·면책 조건은 '
        '보험사와 가입 시점의 약관에 따라 다르므로, 실제 가입·청구 전에 해당 보험사에 확인하시기 바랍니다.</div>')

    related = [by_num(r) for r in p["rel"] if by_num(r)]
    rel_cards = "".join(
        f'<a class="related-card" href="../{q["path"]}">'
        f'<span class="cat">{esc(CATS[q["cat"]]["short"])}</span>'
        f'<strong>{q["th"]}</strong></a>' for q in related)

    prev_p = by_num(p["num"] - 1)
    next_p = by_num(p["num"] + 1)
    pn = ""
    if prev_p or next_p:
        left = (f'<a href="../{prev_p["path"]}"><span class="dir">← 이전 글</span>'
                f'<strong>{prev_p["th"]}</strong></a>') if prev_p else "<span></span>"
        right = (f'<a class="right" href="../{next_p["path"]}"><span class="dir">다음 글 →</span>'
                 f'<strong>{next_p["th"]}</strong></a>') if next_p else "<span></span>"
        pn = f'<nav class="prevnext" aria-label="이전·다음 글">{left}{right}</nav>'

    cat = CATS[p["cat"]]
    crumbs = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": cat["name"],
             "item": f"{BASE_URL}/topics/{cat['slug']}.html"},
            {"@type": "ListItem", "position": 3, "name": plain(title),
             "item": p["url"]},
        ],
    }
    art = {
        "@context": "https://schema.org", "@type": "Article",
        "headline": plain(title), "description": p["desc"],
        "inLanguage": "ko-KR", "author": AUTHOR_REF,
        "publisher": {"@type": "Organization", "name": ORG, "url": BASE_URL + "/"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": p["url"]},
        "datePublished": p.get("date", BUILD_DATE), "dateModified": BUILD_DATE,
        "articleSection": cat["name"], "keywords": ",".join(p["tags"]),
        "image": [BASE_URL + "/assets/planner-leegwanu.jpg"] +
                 [BASE_URL + "/assets/posts/" + im["file"] + ".jpg"
                  for im in media.get("images", [])],
        "isAccessibleForFree": True,
        "about": [{"@type": "Thing", "name": t} for t in p["tags"][:6]],
    }
    graphs = [art, crumbs]
    if media.get("video"):
        v = media["video"]
        graphs.append({
            "@context": "https://schema.org", "@type": "VideoObject",
            "name": v["title"], "description": p["desc"],
            "thumbnailUrl": f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg",
            "uploadDate": v.get("published", BUILD_DATE),
            "embedUrl": f"https://www.youtube.com/embed/{v['id']}",
            "contentUrl": f"https://www.youtube.com/shorts/{v['id']}",
            "inLanguage": "ko-KR",
            "publisher": {"@type": "Organization", "name": ORG, "url": BASE_URL + "/"},
        })
    if p["faq"]:
        graphs.append({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]],
        })
    extra_json = "\n".join(json_script(g) for g in graphs)

    title_tag = plain(title)
    if len(title_tag) > 60:
        title_tag = title_tag[:58] + "…"
    full_title = f"{title_tag} | 이관우 플래너 보장분석"

    doc = head(full_title, p["desc"], rel, p["url"], extra_json,
               keywords=", ".join(p["tags"]), og_type="article")
    doc += f"""
<body>
{header(rel, "library")}
<main id="main">
  <article class="wrap-narrow">
    <header class="article-head">
      <nav class="breadcrumb" aria-label="현재 위치"><ol>
        <li><a href="{rel}index.html">홈</a></li>
        <li><a href="{rel}topics/{cat['slug']}.html">{esc(cat['name'])}</a></li>
        <li aria-current="page">{p['th'][:60]}</li>
      </ol></nav>
      <a class="article-cat" href="{rel}topics/{cat['slug']}.html">{esc(cat['name'])}</a>
      <h1>{p['th']}</h1>
      <div class="article-meta">
        <span class="who">이관우 플래너</span>
        <span>{esc(ORG)}</span>
        <span>읽는 시간 약 {p['rt']}분</span>
        <span>최종 정리 {BUILD_DATE}</span>
      </div>
      {cta_inline()}
    </header>
    <div class="article-body">
      {toc}
      {''.join(body_html)}
      {cta_photo(rel)}
      {notes_html}
      {author_box(rel)}
    </div>
    <section aria-labelledby="rel-title" style="margin-top:34px">
      <h2 id="rel-title" class="section-head" style="font-size:18px">같은 주제의 다른 글</h2>
      <div class="related-grid">{rel_cards}</div>
    </section>
    <div style="margin-top:26px">{cta_block(rel)}</div>
    {pn}
  </article>
</main>
{footer(rel)}
{cta_sticky(rel)}
</body>
</html>
"""
    with open(os.path.join(outdir, filename), "w", encoding="utf-8") as f:
        f.write(doc)
    return p


INDEX = {}


def by_num(n):
    return INDEX.get(n)


# ---------------------------------------------------------------- index page

def build_index():
    cards = []
    for p in sorted(INDEX.values(), key=lambda x: -x["num"]):
        cat = CATS[p["cat"]]
        kw = " ".join(p["tags"] + [cat["name"], cat["short"], "보험", "보장분석"])
        cards.append(f"""<a class="post-card" href="{p['path']}" data-cat="{p['cat']}" data-keywords="{esc(kw)}">
  <span class="cat">{esc(cat['short'])}</span>
  <h3>{p['th']}</h3>
  <p>{esc(p['desc'])}</p>
  <span class="meta"><span>{esc(cat['name'])}</span><span>약 {p['rt']}분</span></span>
</a>""")

    chips = [f'<button class="chip" type="button" data-cat="all" aria-pressed="true">전체 {TOTAL}편</button>']
    for k, c in CATS.items():
        n = len([p for p in INDEX.values() if p["cat"] == k])
        chips.append(f'<button class="chip" type="button" data-cat="{k}" aria-pressed="false">'
                     f'{esc(c["short"])} {n}</button>')

    topic_cards = []
    for k, c in CATS.items():
        n = len([p for p in INDEX.values() if p["cat"] == k])
        topic_cards.append(f"""<a class="topic-card" href="topics/{c['slug']}.html">
  <span class="num">{k:02d}</span>
  <strong>{esc(c['name'])}</strong>
  <span class="count">{n}편의 글 →</span>
</a>""")

    faqs = [
        ("보장분석 상담은 정말 무료인가요?",
         "네. 증권 사진이나 보장분석 자료를 보내주시면 20~30분 통화(또는 카카오톡·문자)로 확인하고, 현재 보장의 좋은 점과 아쉬운 점을 정리해 드립니다. 상담 비용은 받지 않습니다."),
        ("무리하게 보험 가입을 권하지 않나요?",
         "지금 가지고 계신 증권을 기준으로 좋은 점과 아쉬운 점만 짚어 드립니다. 보장이 충분하다면 충분하다고 말씀드리고, 해지보다 조정이 나은 경우에는 조정 쪽을 안내합니다."),
        ("상담하면 어떤 자료를 준비해야 하나요?",
         "보험 증권 사진이나 보장분석 자료 한 장이면 시작할 수 있습니다. 수술·입원 예정이라면 진단명과 수술 예정일, 퇴원 후 받은 서류를 함께 보내주시면 청구 가능 항목까지 확인해 드립니다."),
        ("보내준 개인정보는 어떻게 처리하나요?",
         "이름·연락처·증권 정보는 상담 목적으로만 사용하고 제3자에게 제공하지 않습니다. 상담이 끝나면 1년 뒤 폐기하며, 원하시면 언제든 삭제를 요청하실 수 있습니다."),
        ("사업장 보험도 상담이 되나요?",
         "음식점·카페·학원·매장을 운영하신다면 재난배상책임보험 가입 의무, 화재·시설 배상책임, 직원 단체상해보험까지 한 번에 점검해 드립니다. 만기 갱신일을 놓쳐 보장이 끊기는 경우가 많아 갱신 주기부터 확인합니다."),
    ]
    faq_html = "".join(
        f'<details><summary>{esc(q)}</summary><div class="answer"><p>{esc(a)}</p></div></details>'
        for q, a in faqs)

    home_json = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": BASE_URL + "/#website", "url": BASE_URL + "/",
             "name": SITE_NAME, "inLanguage": "ko-KR",
             "description": f"이관우 플래너가 보험 보장분석·보상청구·단체보험 실무를 정리한 자료실. 실손보험, 수술비·진단비, 청구서류, 사업장 보험, 가족보험 {TOTAL}편.",
             "publisher": {"@id": BASE_URL + "/#person"}},
            {"@type": "Person", "@id": BASE_URL + "/#person", "name": "이관우",
             "alternateName": "이관우 플래너",
             "jobTitle": "보험 설계·보상 상담 (보장분석·보상청구)",
             "description": "보험 설계와 보상 청구를 상담하는 이관우 플래너의 공식 자료실. 신한금융플러스 인슈모아지점 보장케어센터 소속.",
             "image": BASE_URL + "/assets/planner-leegwanu.jpg",
             "url": BASE_URL + "/",
             "worksFor": {"@id": BASE_URL + "/#organization"},
             "knowsAbout": ["보장분석", "보험금 청구", "실손보험", "암 진단비", "단체보험", "배상책임보험", "유병자보험"],
             "sameAs": [BLOG, YOUTUBE, INSTA, THREADS, TIKTOK]},
            {"@type": "FinancialService", "@id": BASE_URL + "/#organization",
             "name": ORG, "alternateName": "이관우 플래너 보장분석·보상청구",
             "description": "보험 보장분석, 보험금 청구 지원, 사업장 단체보험·배상책임 설계를 상담하는 보험 설계·보상 센터.",
             "url": BASE_URL + "/", "areaServed": {"@type": "Country", "name": "대한민국"},
             "provider": {"@id": BASE_URL + "/#person"},
             "serviceType": ["보험 보장분석", "보험금 청구 지원", "단체보험 설계", "배상책임보험 점검"],
             "priceRange": "상담 무료"},
            {"@type": "FAQPage", "@id": BASE_URL + "/#faq",
             "mainEntity": [{"@type": "Question", "name": q,
                             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
            {"@type": "ItemList", "@id": BASE_URL + "/#library",
             "name": f"보험 보장분석·보상청구 자료 {TOTAL}편",
             "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "url": p["url"], "name": plain(p["title"])}
                 for i, p in enumerate(sorted(INDEX.values(), key=lambda x: x["num"]))]},
        ],
    }

    doc = head(
        f"이관우 플래너 | 보험 보장분석·보상청구 자료실 ({TOTAL}편)",
        f"보험 설계·보상 상담을 하는 이관우 플래너의 공식 자료실. 실손보험 1~5세대, 암·뇌·심장 수술비와 진단비, 병원별 청구서류, 사업장 배상책임, 가족보험까지 현장 기준 {TOTAL}편을 텍스트로 정리했습니다.",
        "", BASE_URL + "/", json_script(home_json),
        keywords="보장분석, 보험금청구, 실손보험, 암진단비, 수술비, 단체보험, 배상책임보험, 유병자보험, 이관우플래너, 관악구보험",
        extra_head=f'<link rel="alternate" type="application/json" href="{BASE_URL}/search-index.json" title="글 목록 JSON">')

    doc += f"""
<body>
{header("", "home")}
<main id="main">
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow">보험 설계·보상 상담 · {esc(ORG)}</p>
        <h1>보험은 가입할 때보다,<br><strong>아플 때 제대로 받는 게</strong> 중요합니다</h1>
        <p class="hero-lead">이관우 플래너가 현장에서 실제로 부딪히는 것만 정리했습니다.
        증권에서 놓치는 보장, 청구에서 갈리는 서류, 사업장에서 비는 배상책임까지 — {TOTAL}편의 글을 주제별로 찾아보세요.</p>
        <ul class="hero-points">
          <li>보험을 새로 권하는 사이트가 아닙니다. 이미 가입한 증권을 기준으로 봅니다.</li>
          <li>모든 글은 약관·금융당국 자료·분쟁사례를 근거로 쓰고, 단정하지 않습니다.</li>
          <li>통이미지 없이 본문 전체를 텍스트로 올려, 검색과 AI가 그대로 읽고 인용할 수 있습니다.</li>
        </ul>
        <div class="hero-actions">
          <a class="btn btn-primary" href="check.html">내 보험 누수 1분 셀프 진단</a>
          <a class="btn btn-ghost" href="#library">전체 글 {TOTAL}편 보기</a>
        </div>
      </div>
      <aside class="portrait-card">
        <img src="assets/planner-leegwanu.jpg" alt="이관우 플래너 증명사진" width="800" height="800">
        <div class="portrait-meta">
          <strong>이관우 플래너</strong>
          <span>보험 설계·보상 상담<br>{esc(ORG)}</span>
        </div>
      </aside>
    </div>
  </section>

  <section class="diag-teaser" id="selfcheck">
    <div class="wrap">
      <div class="diag-teaser-card">
        <div class="diag-teaser-main">
          <p class="eyebrow">무료 · 5문항 · 약 1분 · 개인정보 입력 없음</p>
          <h2>내 보험료 누수 1분 셀프 진단</h2>
          <p>실손 세대, 갱신형 비중, 진단비 중복·공백, 검진 이력, 수술·입원 특약 — 5개만 골라 보세요.
          고르는 즉시 <strong>내 상황에서 확인해야 할 점검 포인트</strong>가 나오고, 그 아래에서
          증권 사진 1장으로 <strong>무료 점검표</strong>를 받을 수 있습니다.</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="check.html">1분 셀프 진단 시작</a>
            <a class="btn btn-ghost" href="{FORM}" target="_blank" rel="noopener">무료 점검표 바로 받기</a>
          </div>
          <p class="diag-hero-note">가입·영업 권유 없음 · 결과는 브라우저 안에서만 계산됩니다</p>
        </div>
        <ul class="teaser-points">
          <li><span>01</span>실손 세대 — 1·2세대인지, 5세대 전환·선택형 할인을 볼 시점인지</li>
          <li><span>02</span>갱신형 비중 — 지금 보험료가 만기까지 유지되는지</li>
          <li><span>03</span>진단비 — 겹쳐 있는 곳과 비어 있는 곳</li>
          <li><span>04</span>검진 이력 — 재검·유소견과 고지의무</li>
          <li><span>05</span>수술·입원 특약 — 큰 수술에서 금액을 만드는 담보</li>
        </ul>
      </div>
    </div>
  </section>

  <section class="stat-strip" aria-label="사이트 구성">
    <div class="wrap">
      <ul>
        <li><b>{TOTAL}편</b><span>실무 자료</span></li>
        <li><b>7개</b><span>주제</span></li>
        <li><b>텍스트 100%</b><span>본문·표·체크리스트</span></li>
        <li><b>무료</b><span>보장분석 상담</span></li>
      </ul>
    </div>
  </section>

  <section class="section" id="topics">
    <div class="wrap">
      <div class="section-head">
        <h2>주제별로 찾아보기</h2>
        <p>내 상황과 가장 가까운 주제를 고르면, 그 주제의 글만 모아 볼 수 있습니다.</p>
      </div>
      <div class="topic-grid">
        {''.join(topic_cards)}
      </div>
    </div>
  </section>

  <section class="section" id="library" style="padding-top:8px">
    <div class="wrap">
      <div class="section-head">
        <h2>전체 글 {TOTAL}편</h2>
        <p>주제 탭으로 걸러 보거나, 궁금한 단어를 검색해 보세요. 예: 도수치료, 임플란트, 공탁, 유병자</p>
      </div>
    </div>
    <div class="filter-bar">
      <div class="wrap">
        <div class="filter-top">
          <div class="search-box">
            <label class="skip-link" for="q">글 검색</label>
            <input id="q" type="search" placeholder="궁금한 주제를 입력하세요 (예: 실손 전환, 대장용종, 재난배상)" autocomplete="off" enterkeyhint="search">
            <span class="ico" aria-hidden="true">⌕</span>
          </div>
        </div>
        <div class="chips" role="group" aria-label="주제 필터">
          {''.join(chips)}
        </div>
        <p class="result-line" id="result-count" aria-live="polite">전체 {TOTAL}편</p>
      </div>
    </div>
    <div class="wrap">
      <div class="post-grid" id="post-list">
        {''.join(cards)}
      </div>
      <p class="empty-state" id="empty">검색 결과가 없습니다. 다른 단어로 찾아보시거나, 익명 카톡으로 직접 물어보셔도 됩니다.</p>
    </div>
  </section>

  <section class="section" id="compare-teaser">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">표준 리모델링 비교 예시</p>
        <h2>실제 점검 받으면 이렇게 달라집니다</h2>
        <p>상담에서 가장 자주 만나는 구조를 옮긴 <strong>가상의 예시</strong>입니다. 특정 상품을 권하는 자료가 아닙니다.</p>
      </div>
      <div class="table-scroll compare-table compact">
        <table>
          <caption>점검 전(가정)과 점검 후 예시 — 월 보험료는 40대 후반·증권 3건·월 32만 원 가정에서 계산한 값입니다.</caption>
          <thead><tr><th scope="col">항목</th><th scope="col">점검 전 (가정)</th><th scope="col">점검 후 (예시)</th></tr></thead>
          <tbody>
            <tr><th scope="row">월 보험료</th><td>32만 원</td><td>약 24만 원</td></tr>
            <tr><th scope="row">실손 중복</th><td>2건 (1·2세대)</td><td>1건 유지</td></tr>
            <tr><th scope="row">뇌·심장 진단비</th><td>없음 (공백)</td><td>1,000만 원 보강</td></tr>
            <tr><th scope="row">갱신형 특약</th><td>7개</td><td>3개</td></tr>
            <tr><th scope="row">갱신 시 인상 위험</th><td>큼</td><td>낮음</td></tr>
          </tbody>
        </table>
      </div>
      <p class="legal-note"><strong>꼭 확인해 주세요.</strong> 실제 인물이 아닌 설명용 예시이며, 보험료 절감·보장 추가를 보장하지 않습니다.
      실제 결과는 가입 시기·나이·병력·약관·인수 심사에 따라 달라지고, 해지·감액 시 받을 수 있었던 보장이나 해지환급금이 줄어들 수 있습니다.</p>
      <div class="compare-cta"><a class="btn btn-ghost" href="check.html#compare">비교 예시와 가정 조건 전체 보기</a> <a class="btn btn-primary" href="check.html">내 보험은 어떤지 1분 진단하기</a></div>
    </div>
  </section>

  <section class="section" id="about" style="padding-top:10px">
    <div class="wrap">
      <div class="section-head">
        <h2>이 사이트를 이렇게 만들었습니다</h2>
        <p>글을 읽는 사람과, 글을 읽는 검색·AI 모두에게 같은 내용이 전달되도록 만든 원칙입니다.</p>
      </div>
      <div class="cols-2">
        <div class="panel">
          <h3>1. 본문은 전부 텍스트입니다</h3>
          <p>본문의 비교 기준과 체크리스트는 이미지로 굽지 않고 HTML 텍스트·목록·표로 올렸습니다.
          그래서 화면 낭독기로도 읽히고, 네이버·구글은 물론 AI 검색이 본문을 그대로 인용할 수 있습니다.
          사진은 프로필처럼 장식이 필요한 곳에만 대체텍스트와 함께 씁니다.</p>
          <h3 style="margin-top:16px">2. 근거를 함께 적습니다</h3>
          <p>금융위원회·금융감독원 보도자료와 분쟁조정 사례, 보험사 약관, 국세청 기준처럼 확인 가능한 출처를 글 안에 남겼습니다.
          확인되지 않은 숫자는 쓰지 않고, "무조건 받을 수 있다" 같은 단정도 하지 않습니다.</p>
        </div>
        <div class="panel">
          <h3>3. 실제 상담에서 나온 질문으로 씁니다</h3>
          <p>글의 뼈대는 상담 현장에서 반복되는 질문입니다. 왜 0원이 나왔는지, 같은 수술인데 왜 금액이 다른지,
          갈아타면 무엇을 잃는지 — 이런 질문에 답하는 순서로 구성했습니다.</p>
          <h3 style="margin-top:16px">4. 읽고 끝나지 않게 연결합니다</h3>
          <p>모든 글은 같은 주제의 다른 글로 이어지고, 마지막에는 부담 없는 확인 창구를 둡니다.
          가입 권유가 아니라, 지금 가진 증권을 기준으로 한 점검이 목적입니다.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      {cta_block("")}
    </div>
  </section>

  <section class="section" id="faq" style="padding-top:0">
    <div class="wrap-narrow">
      <div class="section-head">
        <h2>상담 전에 자주 묻는 질문</h2>
      </div>
      <div class="faq">
        {faq_html}
      </div>
    </div>
  </section>
</main>
{footer("")}
</body>
</html>
"""
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc)


# ---------------------------------------------------------------- category pages

def build_categories():
    os.makedirs(os.path.join(ROOT, "topics"), exist_ok=True)
    for k, c in CATS.items():
        posts = sorted([p for p in INDEX.values() if p["cat"] == k], key=lambda x: -x["num"])
        cards = "".join(f"""<a class="post-card" href="../{p['path']}">
  <span class="cat">{esc(c['short'])}</span>
  <h3>{p['th']}</h3>
  <p>{esc(p['desc'])}</p>
  <span class="meta"><span>약 {p['rt']}분</span></span>
</a>""" for p in posts)
        others = "".join(
            f'<a class="related-card" href="{o["slug"]}.html"><span class="cat">주제</span>'
            f'<strong>{esc(o["name"])}</strong></a>'
            for kk, o in CATS.items() if kk != k)
        coll = {
            "@context": "https://schema.org", "@type": "CollectionPage",
            "name": c["name"], "description": c["blurb"], "inLanguage": "ko-KR",
            "url": f"{BASE_URL}/topics/{c['slug']}.html",
            "isPartOf": {"@id": BASE_URL + "/#website"},
            "mainEntity": {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": p["url"], "name": plain(p["title"])}
                for i, p in enumerate(posts)]},
        }
        doc = head(f"{c['name']} ({len(posts)}편) | 이관우 플래너 보장분석",
                   c["blurb"], "../", f"{BASE_URL}/topics/{c['slug']}.html", json_script(coll),
                   keywords=f"{c['short']}, 보장분석, 보험금청구, 이관우플래너")
        doc += f"""
<body>
{header("../", "library")}
<main id="main">
  <section class="cat-hero">
    <div class="wrap">
      <nav class="breadcrumb" aria-label="현재 위치"><ol>
        <li><a href="../index.html">홈</a></li>
        <li aria-current="page">{esc(c['name'])}</li>
      </ol></nav>
      <h1>{esc(c['name'])}</h1>
      <p>{esc(c['blurb'])}</p>
      <p style="font-size:14px;color:#6c7885">이 주제 {len(posts)}편 · 전체 {TOTAL}편</p>
    </div>
  </section>
  <section class="section" style="padding-top:14px">
    <div class="wrap">
      <div class="post-grid">
        {cards}
      </div>
      <div style="margin-top:34px">{cta_block()}</div>
      <h2 class="section-head" style="font-size:18px;margin-top:38px">다른 주제</h2>
      <div class="related-grid">{others}</div>
    </div>
  </section>
</main>
{footer("../")}
</body>
</html>
"""
        with open(os.path.join(ROOT, "topics", f"{c['slug']}.html"), "w", encoding="utf-8") as f:
            f.write(doc)


# ---------------------------------------------------------------- self-diagnosis page

DIAG_Q = [
    dict(n=1, key="silson", short="실손 세대",
         q="실손보험은 몇 세대인가요?",
         help="증권 첫 장의 '최초 가입일'로 갈립니다. 모르셔도 괜찮습니다.",
         opts=[
             ("1·2세대 (2017년 3월 이전 가입)", "leak",
              "1·2세대는 재가입 조항에 따라 다릅니다. 2013년 3월 이전 가입 계약은 5세대 계약전환(예시 3년 50% 할인)과 "
              "선택형 할인(고른 항목을 빼고 약 30~40% 할인)의 대상이 될 수 있고, 어느 쪽이 유리한지는 할인율이 아니라 지난 1년 청구 내역으로 갈립니다. "
              "한 번 고르면 되돌리기 어려운 결정이라 고지서 앞에서 바로 정하지 않는 게 좋습니다."),
             ("3세대 (2017년 4월~2021년 6월 가입)", "check",
              "3세대는 같은 세대라도 가입 시기와 특약 구성에 따라 비급여 보장 범위가 다릅니다. "
              "도수치료·비급여 주사가 내 특약에 붙어 있는지, 한도가 얼마인지 먼저 확인해 두면 청구할 때 헛걸음이 줄어듭니다."),
             ("4세대 (2021년 7월~2026년 5월 가입)", "check",
              "4세대는 직전 1년 비급여 보험금이 100만 원을 넘으면 다음 갱신 때 보험료가 할증됩니다. "
              "기준은 청구일이 아니라 지급일이고, 갱신일 3개월 전에 정리해야 하는 항목이 있어 연말에 확인이 필요합니다."),
             ("5세대 (2026년 5월 6일 이후 가입)", "ok",
              "5세대는 비급여를 중증·비중증으로 나눠 한도와 자기부담이 다릅니다. "
              "통원 도수치료처럼 관리급여로 바뀐 항목은 돌려받는 몫이 거의 없으니, 비급여 지출이 많다면 다른 세대와 비교해 볼 여지가 있습니다."),
             ("잘 모르겠다", "check",
              "증권 첫 장의 '최초 가입일' 하나로 세대가 갈립니다. 세대를 모르면 점검 방향 자체가 달라지니, "
              "증권 사진 한 장으로 먼저 확인하는 것이 순서입니다."),
         ]),
    dict(n=2, key="renew", short="갱신형 비중",
         q="지금 보험에서 갱신형 특약이 차지하는 비중은?",
         help="증권에 '갱신형' 표시와 갱신 주기(10년·20년)가 적혀 있습니다.",
         opts=[
             ("갱신형이 많다", "leak",
              "갱신형은 10·20년마다 보험료를 다시 계산합니다. 지금 내는 금액이 만기까지 유지된다고 보고 설계했다면, "
              "갱신 시점의 인상 폭을 미리 계산해 두어야 나중에 줄일 곳을 찾게 됩니다."),
             ("비갱신 위주다", "ok",
              "비갱신은 보험료가 고정된 대신 처음 금액이 높습니다. 잘 잡아둔 비갱신 담보는 유지하고, "
              "갱신형으로 남은 담보만 정리하는 순서가 일반적입니다."),
             ("반반 섞여 있다", "check",
              "갱신형과 비갱신이 섞여 있다면 담보별로 남길 것과 줄일 것을 나눠야 합니다. "
              "같은 보장이라도 갱신 주기와 만기가 다르면 총납입액이 크게 벌어집니다."),
             ("모르겠다", "check",
              "증권에서 '갱신형' 표시와 갱신 주기를 찾아 표시해 보세요. 이 표시가 있는 특약이 보험료 인상의 주된 원인입니다."),
         ]),
    dict(n=3, key="diagnosis", short="진단비",
         q="암·뇌·심장 진단비는 어떻게 되어 있나요?",
         help="'진단비'가 붙은 특약을 모두 세어 보시면 됩니다.",
         opts=[
             ("여러 보험에 겹쳐 있다", "check",
              "진단비는 정액 담보라 겹쳐 있어도 각각 지급됩니다. 다만 같은 사유에 몰려 있고 뇌·심장처럼 다른 담보가 비어 있는 경우가 많아, "
              "총액보다 '빈 곳'을 먼저 봅니다."),
             ("한 보험에만 있다", "check",
              "가입 시기와 금액을 함께 봐야 합니다. 오래전 가입한 진단비는 금액만이 아니라 지급 사유(일반암·유사암·제자리암)를 확인해야 "
              "실제 치료에서 쓰이는지 판단할 수 있습니다."),
             ("아예 없다", "leak",
              "암·뇌·심장 진단비가 없다면 수술·입원 때 실손 외에 받을 정액 담보가 없는 상태입니다. "
              "나이와 병력에 따라 지금 가입할 수 있는 범위가 달라지니, 가입 가능 여부부터 확인하는 것이 순서입니다."),
             ("모르겠다", "check",
              "'진단비'가 들어간 특약을 모두 찾아 이름·가입금액·지급 사유 세 칸을 적어보세요. 5분이면 정리됩니다."),
         ]),
    dict(n=4, key="checkup", short="검진 이력",
         q="최근 건강검진에서 재검·유소견이 있었나요?",
         help="가입 전 고지의무와 이어지는 항목입니다.",
         opts=[
             ("재검·유소견이 있었다", "leak",
              "재검·유소견은 가입 전 고지의무와 연결됩니다. 3개월·1년·5년 기준과 질문표 문구에 따라 가입 가능한 상품이 달라지므로, "
              "결과지를 먼저 정리해 두면 상담이 짧아집니다. 결과가 아직 정리 전이라면 결과가 나온 뒤 판단하는 편이 안전합니다."),
             ("없다", "ok",
              "지금은 고지에서 걸리는 항목이 없어도, 검진에서 새로 진단이 붙으면 그때부터 고지 대상이 됩니다. "
              "필요한 보장은 검진 결과가 나온 뒤에 판단해도 늦지 않습니다."),
             ("최근 검진을 안 받았다", "check",
              "고지의무는 검진 여부가 아니라 '알고 있던 사실'을 기준으로 합니다. 병원에서 들은 진단이나 재검 권유가 있었다면 그것부터 정리해 두세요."),
         ]),
    dict(n=5, key="surgery", short="수술·입원 특약",
         q="수술·입원 관련 특약은 무엇이 있나요?",
         help="'수술'이 들어간 특약의 이름과 가입금액을 보시면 됩니다.",
         opts=[
             ("질병수술비만 있다", "leak",
              "질병수술비는 폭이 넓은 대신 금액이 작습니다. 같은 수술에서 금액을 만드는 것은 1~5종 종수술비·N대 수술비라, "
              "이 담보가 비어 있으면 큰 수술에서 차이가 납니다."),
             ("종수술비·N대 수술비가 있다", "ok",
              "종수술비는 분류표에서 내 수술이 몇 종인지가 금액을 가릅니다. 인공관절·부분치환처럼 특약마다 제외 조건이 있으니 "
              "이름과 지급 조건을 함께 봐야 합니다."),
             ("입원일당만 있다", "leak",
              "입원일당은 입원한 날 수만큼 나오는 담보입니다. 수술 자체에 대한 정액 담보는 없어서 실손·입원일당·수술비는 서로를 대신하지 못합니다."),
             ("모르겠다", "check",
              "증권에서 '수술'이 들어간 특약을 모두 찾아 이름·가입금액·지급 사유(질병/상해)를 적어보세요. 이 세 줄이 청구 금액을 가릅니다."),
         ]),
]

CHECK_FAQ = [
    ("진단 결과만으로 보험료가 줄어드나요?",
     "아니요. 진단은 '어디를 봐야 하는지' 알려주는 점검 포인트입니다. 실제로 줄일 수 있는 항목과 금액은 증권·약관·해지 불이익을 확인해야 정해집니다. "
     "줄일 곳이 없는 경우도 많습니다."),
    ("점검을 받으면 보험을 새로 가입해야 하나요?",
     "아닙니다. 지금 가지고 계신 증권을 기준으로 좋은 점과 아쉬운 점만 짚어 드립니다. 보장이 충분하면 충분하다고 말씀드리고, "
     "해지보다 조정이 나은 경우에는 조정 쪽을 안내합니다."),
    ("증권이 여러 개인데 다 보내야 하나요?",
     "본인 명의 증권 전체가 좋습니다. 보험사 앱의 '내 보험' 목록을 캡처해 보내주셔도 됩니다. 3~4장이면 충분합니다."),
    ("진단만 해도 개인정보를 입력해야 하나요?",
     "아니요. 5문항은 브라우저 안에서만 계산되고 어디에도 저장·전송되지 않습니다. 연락처는 점검표를 신청하실 때만 받습니다."),
    ("상담 비용과 개인정보 처리는 어떻게 되나요?",
     "상담 비용은 없습니다. 이름·연락처·증권 정보는 상담 목적으로만 사용하고 제3자에게 제공하지 않으며, 상담이 끝나면 1년 뒤 폐기합니다. "
     "원하시면 언제든 삭제를 요청하실 수 있습니다."),
]


def diag_html():
    """5문항 진단 폼 — JS 없이도 문항별 점검 포인트가 DOM에 존재한다."""
    out = []
    for q in DIAG_Q:
        n = q["n"]
        opts = []
        pts = []
        for i, (label, sig, point) in enumerate(q["opts"]):
            oid = f"q{n}_{i}"
            opts.append(
                f'<label class="diag-opt" for="{oid}">'
                f'<input type="radio" name="q{n}" id="{oid}" value="{i}" '
                f'data-q="{n}" data-label="{esc(label)}" data-signal="{sig}">'
                f'<span>{esc(label)}</span></label>')
            pts.append(
                f'<div class="diag-point" data-q="{n}" data-idx="{i}" data-signal="{sig}">'
                f'<p class="diag-point-label">{esc(label)}</p>'
                f'<p>{esc(point)}</p></div>')
        out.append(f"""<fieldset class="diag-q" data-q="{n}" data-title="{esc(q['short'])}">
  <legend><span class="qn">{n:02d}</span>{esc(q['q'])}</legend>
  <p class="q-help">{esc(q['help'])}</p>
  <div class="diag-opts">
    {''.join(opts)}
  </div>
  <div class="diag-points">
    {''.join(pts)}
  </div>
</fieldset>""")
    return "\n".join(out)


def build_check():
    faq = CHECK_FAQ
    page = {
        "@context": "https://schema.org", "@type": "WebApplication",
        "name": "내 보험료 누수 1분 셀프 진단",
        "url": CHECK,
        "applicationCategory": "FinanceApplication",
        "operatingSystem": "모든 웹 브라우저",
        "inLanguage": "ko-KR",
        "isAccessibleForFree": True,
        "description": "실손 세대·갱신형 비중·진단비 중복과 공백·검진 이력·수술 특약 5문항으로 지금 확인할 보험 점검 포인트를 알려주는 무료 셀프 진단입니다.",
        "provider": {"@type": "Person", "name": "이관우", "alternateName": "이관우 플래너",
                     "jobTitle": "보험 설계·보상 상담", "url": BASE_URL + "/"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
    }
    crumbs = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "내 보험료 누수 1분 셀프 진단", "item": CHECK},
        ],
    }
    faq_json = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq],
    }
    extra_json = "\n".join(json_script(o) for o in (page, crumbs, faq_json))
    q_summary = " · ".join(q["q"].replace("?", "") for q in DIAG_Q)

    doc = head("내 보험료 누수 1분 셀프 진단 | 이관우 플래너 보장분석",
               "실손 세대, 갱신형 비중, 진단비 중복·공백, 검진 이력, 수술·입원 특약 5문항으로 내 보험에서 새는 돈과 비어 있는 보장을 1분 만에 확인하세요. 무료·가입 권유 없음.",
               "", CHECK, extra_json,
               keywords="보험료 누수, 보험 점검, 셀프 진단, 보장분석, 갱신형 특약, 실손 세대, 진단비 중복, 무료 점검표, 이관우 플래너",
               extra_head='<noscript><style>.diag-point{display:block}</style></noscript>')

    faq_html = "".join(
        f'<details><summary>{esc(q)}</summary><div class="answer"><p>{esc(a)}</p></div></details>'
        for q, a in faq)

    doc += f"""
<body class="page-check">
{header("", "check")}
<main id="main">
  <section class="diag-hero">
    <div class="wrap">
      <nav class="breadcrumb" aria-label="현재 위치"><ol>
        <li><a href="index.html">홈</a></li>
        <li aria-current="page">내 보험료 누수 1분 셀프 진단</li>
      </ol></nav>
      <p class="eyebrow">무료 · 5문항 · 약 1분 · 개인정보 입력 없음</p>
      <h1>내 보험료, 어디서 새고 있을까요?</h1>
      <p class="diag-lead">증권을 꺼내지 않아도 됩니다. 아래 5개만 골라 주세요.
      고르는 즉시 <strong>내 상황에서 확인해야 할 점검 포인트</strong>가 나오고, 그 아래에서
      <strong>내 증권 기준 무료 점검표</strong>를 신청할 수 있습니다.</p>
      <ul class="diag-chips" aria-label="진단 항목">
        <li>실손 세대</li><li>갱신형 비중</li><li>진단비 중복·공백</li><li>검진 이력</li><li>수술·입원 특약</li>
      </ul>
      <p class="diag-hero-note">가입·영업 권유 없음 · 결과는 브라우저 안에서만 계산되고 저장되지 않습니다.</p>
    </div>
  </section>

  <section class="section" id="diagnose">
    <div class="wrap-narrow">
      <div id="diag-form" class="diag-form">
        {diag_html()}

        <section class="diag-summary" id="diag-summary" aria-live="polite">
          <div class="diag-count-row">
            <div><span class="b" id="diag-done">0</span><span class="s">/ 5 응답</span></div>
            <div><span class="b leak" id="diag-leak">0</span><span class="s">누수 신호</span></div>
            <div><span class="b chk" id="diag-check">0</span><span class="s">확인 필요</span></div>
          </div>
          <h2 id="diag-result-title">점검 포인트가 여기에 모입니다</h2>
          <ul class="diag-result-list" id="diag-result-list"></ul>
          <p class="diag-result-empty" id="diag-result-empty">문항을 하나 골라 보세요. 고른 항목의 점검 포인트가 바로 표시됩니다.</p>
          <div class="diag-cta">
            <p class="kicker">다음 단계 — 내 증권으로 확인</p>
            <h3>내 증권 기준 무료 점검표 받기</h3>
            <p>위 5문항은 방향만 알려 줍니다. 실제로 새는 돈과 빈 보장은 증권과 약관을 봐야 확정됩니다.
            증권 사진 1장이면 새는 돈·빈 보장·청구 가능 항목을 정리한 점검표를 받아보실 수 있습니다. 상담은 무료입니다.</p>
            <div class="cta-actions">
              <a class="btn btn-primary" href="{FORM}" target="_blank" rel="noopener">내 증권 기준 무료 점검표 받기 (1분 폼)</a>
              <a class="btn btn-ghost" href="{KAKAO}" target="_blank" rel="noopener">익명 카톡으로 바로 물어보기</a>
            </div>
            <p class="cta-note">이름·연락처·증권 정보는 상담 목적으로만 사용하고 제3자에게 제공하지 않습니다.</p>
          </div>
          <p class="diag-disclaimer">진단 결과는 일반적인 점검 포인트입니다. 보장 여부와 지급 금액, 보험료는 가입한 상품의 약관과 인수 심사 결과에 따르며, 이 진단만으로 보험료가 줄어든다고 단정하지 않습니다.</p>
        </section>
      </div>
    </div>
  </section>

  <section class="section" id="why-now">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">왜 지금인가</p>
        <h2>점검을 미루면 선택지가 줄어드는 세 가지 시점</h2>
        <p>보험은 가입할 때보다 <strong>갱신·청구 시점</strong>에 손해가 갈립니다. 아래 세 시점이 내 증권에 해당되는지부터 보세요.</p>
      </div>
      <ol class="step-list why-list">
        <li><span class="n">01</span><strong>갱신 고지서가 오는 시기</strong><span>갱신형은 10·20년마다 보험료를 다시 계산합니다. 갱신일이 지나면 인상된 보험료로 시작하고, 같은 보장을 새로 담을 때의 보험료는 나이가 들수록 높아집니다.</span></li>
        <li><span class="n">02</span><strong>4세대 비급여 할증은 '지급일' 기준</strong><span>직전 1년 비급여 보험금이 100만 원을 넘으면 다음 갱신 때 보험료가 할증됩니다. 청구일이 아니라 지급일 기준이고, 갱신일 3개월 전에 정리해야 하는 항목이 있습니다.</span></li>
        <li><span class="n">03</span><strong>건강검진 결과와 고지의무</strong><span>재검·유소견은 가입 전 고지의무와 연결됩니다. 검진 결과가 나온 뒤에 판단해도 늦지 않지만, 이미 알고 있는 병력과 복용약은 미리 정리해 두면 상담이 짧아집니다.</span></li>
      </ol>
    </div>
  </section>

  <section class="section" id="compare" style="background:#fff;border-top:1px solid var(--line-soft);border-bottom:1px solid var(--line-soft)">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">표준 리모델링 비교 예시</p>
        <h2>실제 점검 받으면 이렇게 달라집니다</h2>
        <p>상담에서 가장 자주 만나는 구조를 그대로 옮긴 <strong>가상의 예시</strong>입니다. 특정 상품을 권하는 자료가 아니고, 아래 금액은 가정에 따라 계산한 값입니다.</p>
      </div>
      <div class="assume-box">
        <strong>이 예시의 가정 조건</strong>
        <ul>
          <li>40대 후반 직장인, 배우자와 자녀 2명</li>
          <li>2010년 전후 가입한 증권 3건 (본인 2건·가족 1건)</li>
          <li>월 보험료 합계 32만 원 · 갱신형 특약 7개 · 비갱신 3개</li>
          <li>실손 2건 중복(1·2세대) · 암 진단비 1,000만 원 · 뇌·심장 진단비 없음</li>
          <li>최근 3년 청구 이력 없음</li>
        </ul>
        <p>실제 인물이 아니라 설명을 위한 가정입니다. 같은 조건이라도 가입 시기·나이·병력·약관에 따라 결과는 달라집니다.</p>
      </div>
      <div class="table-scroll compare-table">
        <table>
          <caption>점검 전(가정)과 점검 후 예시 — 금액은 위 가정에 따른 계산값입니다.</caption>
          <thead><tr><th scope="col">항목</th><th scope="col">점검 전 (가정)</th><th scope="col">점검 후 (예시)</th><th scope="col">무엇을 확인했나</th></tr></thead>
          <tbody>
            <tr><th scope="row">월 보험료</th><td>32만 원</td><td>약 24만 원</td><td>중복 실손 1건과 쓰지 않는 갱신형 특약을 정리(유지 담보·해지 불이익 확인 후)</td></tr>
            <tr><th scope="row">실손 중복</th><td>2건 (1·2세대)</td><td>1건 유지</td><td>지난 1년 청구 내역으로 유지·선택형 할인·5세대 전환을 비교</td></tr>
            <tr><th scope="row">뇌·심장 진단비</th><td>없음 (공백)</td><td>1,000만 원 보강</td><td>비갱신으로 설계해 갱신 부담 없이 고정</td></tr>
            <tr><th scope="row">갱신형 특약</th><td>7개</td><td>3개</td><td>갱신 주기·만기를 확인해 남길 담보만 유지</td></tr>
            <tr><th scope="row">갱신 시 인상 위험</th><td>큼</td><td>낮음</td><td>갱신형 비중을 줄인 결과 — 인상 폭은 상품·나이에 따라 다름</td></tr>
            <tr><th scope="row">청구 누락 점검</th><td>1회성</td><td>연 1회 정기 점검</td><td>갱신일·만기·청구 이력을 캘린더로 관리</td></tr>
          </tbody>
        </table>
      </div>
      <p class="legal-note"><strong>꼭 확인해 주세요.</strong> 위 표는 일반적인 중복·갱신형 정리 예시이며, 특정 상품의 가입을 권유하거나 보험료 절감·보장 추가를 보장하지 않습니다.
      실제 보험료와 보장은 가입 시기·나이·병력·약관·인수 심사에 따라 달라지고, 해지·감액 시 이미 받은 보장이나 해지환급금이 줄어들 수 있습니다.
      점검에서 보험료가 줄지 않는 경우도 많습니다. 정리 전에 반드시 유지 담보와 해지 불이익을 확인하세요.</p>
      <div class="compare-cta"><a class="btn btn-primary" href="#diagnose">내 보험은 어떤지 1분 진단하기</a></div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="section-head"><h2>점검은 이렇게 진행됩니다</h2><p>진단을 마친 뒤 실제 점검으로 넘어가면 이 순서로 진행합니다.</p></div>
      <ol class="step-list">
        <li><span class="n">1</span><strong>증권 사진 1장</strong><span>보험사 앱의 '내 보험' 목록 캡처나 증권 첫 장이면 시작할 수 있습니다. 3~4장이면 충분합니다.</span></li>
        <li><span class="n">2</span><strong>20~30분 확인</strong><span>통화·카카오톡·문자 중 편한 방법으로 진행합니다. 새는 돈, 비어 있는 보장, 청구 가능한 항목을 함께 봅니다.</span></li>
        <li><span class="n">3</span><strong>점검표 정리</strong><span>좋은 점·아쉬운 점·조정할 부분을 한 장으로 정리해 드립니다. 그 자리에서 가입을 결정하지 않아도 됩니다.</span></li>
      </ol>
    </div>
  </section>

  <section class="section" id="faq" style="padding-top:0">
    <div class="wrap-narrow">
      <div class="section-head"><h2>진단 전에 자주 묻는 질문</h2></div>
      <div class="faq">{faq_html}</div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">{cta_block("")}</div>
  </section>
</main>
<div class="diag-sticky" id="diag-sticky">
  <a class="btn btn-primary btn-sm" href="{FORM}" target="_blank" rel="noopener">무료 점검표 받기</a>
  <a class="btn btn-ghost btn-sm" href="#diagnose">진단 이어하기</a>
</div>
{footer("")}
<script src="assets/diagnosis.js" defer></script>
</body>
</html>
"""
    with open(os.path.join(ROOT, "check.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    return q_summary


# ---------------------------------------------------------------- meta files

def build_meta():
    urls = [(BASE_URL + "/", "1.0")]
    urls += [(CHECK, "0.9")]
    urls += [(f"{BASE_URL}/topics/{c['slug']}.html", "0.8") for c in CATS.values()]
    urls += [(p["url"], "0.7") for p in sorted(INDEX.values(), key=lambda x: x["num"])]
    items = "\n".join(
        f'  <url>\n    <loc>{u}</loc>\n    <lastmod>{BUILD_DATE}</lastmod>\n'
        f'    <changefreq>{"weekly" if w == "1.0" else "monthly"}</changefreq>\n'
        f'    <priority>{w}</priority>\n  </url>' for u, w in urls)
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + items + "\n</urlset>\n")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sitemap)

    robots = f"""# robots.txt — 이관우 플래너 보장분석·보상청구 자료실
User-agent: *
Allow: /

# 검색·AI 크롤러 허용 (본문을 그대로 읽고 인용해도 됩니다)
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: CCBot
Allow: /
User-agent: Yeti
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(robots)

    lines = []
    lines.append("# 이관우 플래너 — 보장분석·보상청구 자료실")
    lines.append("")
    lines.append("> 보험 설계·보상 상담을 하는 이관우 플래너(신한금융플러스 인슈모아지점 보장케어센터)의 공식 자료실입니다.")
    lines.append(f"> 실손보험 1~5세대, 암·뇌·심장 수술비·진단비, 병원별 청구서류, 사업장 배상책임·단체보험, 가족보험까지 {TOTAL}편을")
    lines.append("> 약관·금융당국 자료·분쟁사례에 근거해 정리했습니다. 본문 전체가 HTML 텍스트와 표로 공개되어 있어 그대로 인용할 수 있습니다.")
    lines.append("")
    lines.append("## 사이트 정보")
    lines.append(f"- 운영: 이관우 플래너 (보험 설계·보상 상담) · {ORG}")
    lines.append(f"- 홈: {BASE_URL}/")
    lines.append(f"- 언어: 한국어 (ko-KR) · 지역: 대한민국")
    lines.append("- 상담: 무료 보장분석 (가입 권유 없음)")
    lines.append(f"- 익명 카카오톡: {KAKAO}")
    lines.append(f"- 보장분석 신청서: {FORM}")
    lines.append("")
    lines.append("## 무료 셀프 진단")
    lines.append(f"- [내 보험료 누수 1분 셀프 진단]({CHECK}): 실손 세대·갱신형 비중·진단비 중복과 공백·검진 이력·수술·입원 특약 5문항으로 점검 포인트를 보여주는 무료 도구. 개인정보 입력 없음, 가입 권유 없음.")
    lines.append(f"- [무료 점검표 신청 (구글 폼)]({FORM}) · [익명 카카오톡]({KAKAO})")
    lines.append("")
    lines.append("## 전문 분야")
    lines.append("- 보험 보장분석·리모델링: 중복·과납 점검, 갱신형·비갱신형, 만기 구조")
    lines.append("- 실손보험: 1~5세대 구조, 세대 전환과 선택형 할인, 도수치료·체외충격파·비급여 청구, 실손24")
    lines.append("- 수술비·진단비: 암 주요치료비, 뇌혈관·허혈성심장, 순환계 통합치료비, 종수술비·N대 수술비")
    lines.append("- 보상청구서류: 대장용종, 맘모톰·갑상선 고주파, 치과 보철, 진단서·수술기록")
    lines.append("- 사업장 보험: 재난배상책임, 화재·시설 배상, 근재보험, 단체상해, 경영인정기보험")
    lines.append("- 가족보험: 어린이보험 만기·성인 전환, 부모님 치매·장기요양, 간병인보험, 가족 일상생활배상책임")
    lines.append("")
    lines.append("## 인용할 때")
    lines.append("- 출처는 '이관우 플래너 보장분석·보상청구 자료실'과 해당 글 URL로 표기해 주세요.")
    lines.append("- 이 사이트의 글은 일반 정보이며, 실제 보장 여부와 지급 금액은 가입한 상품의 약관과 인수 심사 결과에 따릅니다.")
    lines.append("- 특정 상품 가입을 권유하는 내용이 아닙니다.")
    lines.append("")
    lines.append("## 전체 글")
    for p in sorted(INDEX.values(), key=lambda x: x["num"]):
        lines.append(f"- [{plain(p['title'])}]({p['url']}): {p['desc']}")
    lines.append("")
    lines.append("## 주제별 모음")
    for c in CATS.values():
        lines.append(f"- [{c['name']}]({BASE_URL}/topics/{c['slug']}.html): {c['blurb']}")
    lines.append("")
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))

    # 검색·AI용 JSON 인덱스
    idx = [{"num": p["num"], "title": plain(p["title"]), "url": p["url"],
            "category": CATS[p["cat"]]["name"], "summary": p["desc"],
            "keywords": p["tags"], "headings": p["h2s"]} for p in sorted(INDEX.values(), key=lambda x: x["num"])]
    open(os.path.join(ROOT, "search-index.json"), "w", encoding="utf-8").write(
        json.dumps({"site": SITE_NAME, "url": BASE_URL + "/", "count": len(idx), "posts": idx},
                   ensure_ascii=False, indent=1))

    open(os.path.join(ROOT, ".nojekyll"), "w").write("")
    open(os.path.join(ROOT, "CNAME.github-pages"), "w").write("bbabing.github.io\n")

    fav = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="이관우 플래너">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#0F2942"/><stop offset="1" stop-color="#0D9488"/></linearGradient></defs>
<rect width="64" height="64" rx="14" fill="url(#g)"/>
<path d="M20 22h24M32 22v22M24 32h16" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
<rect x="26" y="40" width="12" height="4" rx="2" fill="#7fd8cd"/>
</svg>
'''
    open(os.path.join(ROOT, "assets", "favicon.svg"), "w", encoding="utf-8").write(fav)

    # 404
    doc = head("페이지를 찾을 수 없습니다 | 이관우 플래너 보장분석", "요청하신 페이지가 없습니다. 전체 글 목록에서 다시 찾아보세요.",
               "/", BASE_URL + "/404.html")
    doc += f"""
<body>
{header("/")}
<main id="main" class="wrap-narrow" style="padding:60px 22px">
  <h1 style="color:#0f2942;font-size:28px">페이지를 찾을 수 없습니다</h1>
  <p>주소가 바뀌었거나 삭제된 글입니다. 전체 글에서 다시 찾아보세요.</p>
  <p><a class="btn btn-primary" href="/">전체 글 {TOTAL}편 보기</a></p>
</main>
{footer("/")}
</body>
</html>
"""
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(doc)


def main():
    prepare_post_assets()
    for p in P:
        build_post(p)
    # 포스트 상호 참조용 인덱스 구성
    for p in P:
        INDEX[p["num"]] = p
    # 2차: 상호 링크가 INDEX를 필요로 하므로 다시 렌더
    for p in P:
        build_post(p)
    build_index()
    build_categories()
    build_check()
    build_meta()
    print("built", len(P), "posts")


if __name__ == "__main__":
    main()
