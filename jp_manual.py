# -*- coding: utf-8 -*-
"""JP-PDF EDITOR 사용 설명서 (도움말 → 사용 설명서, F1)

* 내용은 MANUAL (장 목록). 장 = dict(id, icon, title, lead, blocks)
* blocks: ("h", 소제목) ("p", 문단) ("ul", [항목]) ("ol", [순서]) ("def", [(용어, 설명)])
          ("tip", 팁) ("qa", [(질문, 답)]) ("keys", [(묶음 이름, [(키, 설명)])])
* 글 안의 표시:  **굵게**   [[키]] = 키 모양   {아이콘} = jp_ui 선 아이콘
* ManualWindow: 왼쪽 목차·찾기 + 오른쪽 본문(tk.Text, 읽기 전용). 창은 하나만 연다 (open_manual)
"""
import re
import time
import tkinter as tk

import jp_ui as ui

APP = "JP-PDF EDITOR"

MANUAL = [
    dict(id="start", icon="book", title="시작하기",
         lead="JP-PDF EDITOR는 설치 없이 바로 쓰는 오프라인 PDF 편집기입니다. "
              "인터넷 연결이 필요 없고, 편집한 파일은 내 PC에만 저장됩니다.",
         blocks=[
             ("h", "레이어 방식이란?"),
             ("p", "텍스트·형광펜·도형·이미지는 PDF에 바로 새겨지지 않고, 페이지 위에 **레이어 개체**로 얹힙니다. "
                   "그래서 언제든 다시 선택해 옮기고, 크기와 색을 바꾸고, 지울 수 있습니다."),
             ("p", "개체는 **PDF로 저장**할 때 비로소 PDF에 합쳐집니다. 나중에 다시 고칠 생각이라면 "
                   "**작업파일 저장**(.pdfedit)으로도 저장해 두세요."),
             ("h", "처음 써 보기"),
             ("ol", ["화면 가운데 **PDF 열기**를 누르거나 [[Ctrl+O]]로 PDF를 엽니다. 탐색기에서 PDF 파일을 "
                     "창으로 **끌어다 놓아도** 열립니다. 빈 문서가 필요하면 **파일 → 새 PDF (빈 A4)**를 고릅니다.",
                     "왼쪽 도구 레일에서 도구를 고릅니다: {text} 텍스트, {highlighter} 형광펜, {shape} 도형",
                     "페이지 위를 클릭하거나 드래그해 개체를 추가하고, 오른쪽 **속성 카드**에서 색·크기를 바꿉니다.",
                     "다 되면 오른쪽 위 **PDF로 저장**을 누릅니다. 계속 고칠 예정이면 **작업파일 저장**도 해 둡니다."]),
             ("tip", "이 설명서는 언제든 [[F1]]로 다시 열 수 있습니다. 단축키만 빠르게 보려면 "
                     "도구 레일 맨 아래 {help}를 누르세요."),
         ]),
    dict(id="screen", icon="layout", title="화면 구성",
         lead="위쪽 명령 바, 왼쪽 도구 레일과 페이지 패널, 가운데 페이지 화면, 오른쪽 속성·레이어 카드로 나뉩니다.",
         blocks=[
             ("h", "위쪽 명령 바"),
             ("ul", ["**파일 · 편집 · 도구 · 도움말** 메뉴",
                     "{open} 열기, {save} 저장, {undo} 실행 취소",
                     "{chevron-left} {chevron-right} 이전·다음 페이지, 페이지 번호 칸(번호를 입력하고 [[Enter]])",
                     "{zoom-out} {zoom-in} 축소·확대, 배율(%)을 누르면 배율 목록, {fit-width} 너비 맞춤",
                     "**작업파일 저장**(레이어 유지)과 **PDF로 저장**(레이어 합침)"]),
             ("h", "왼쪽 도구 레일"),
             ("ul", ["{select} 선택 [[V]] · {hand} 화면 이동 [[H]] · {text} 텍스트 [[T]] · "
                     "{highlighter} 형광펜 [[M]] · {shape} 도형 [[S]]",
                     "{keep-tool} **연속 그리기**: 켜 두면 개체를 만든 뒤에도 같은 도구가 유지됩니다. "
                     "꺼져 있으면 하나 만든 직후 선택 도구로 돌아갑니다.",
                     "{help} 단축키 도움말"]),
             ("h", "페이지 패널"),
             ("p", "페이지 썸네일 목록입니다. 클릭하면 그 페이지로 가고, [[Ctrl]]·[[Shift]]+클릭으로 여러 페이지를 고릅니다. "
                   "위쪽 {plus}는 페이지 추가, {more}는 위치 이동·분할/추출, 아래쪽 버튼은 회전·순서 이동·삭제입니다. "
                   "PDF 파일을 이 목록에 끌어다 놓으면 놓은 자리에 페이지가 들어갑니다."),
             ("h", "속성 카드"),
             ("p", "선택한 개체에 맞는 항목만 보입니다. 아무것도 선택하지 않았으면 지금 고른 도구로 "
                   "**새로 만들 개체**의 속성이 나옵니다. 카드 맨 위 안내 글로 어느 쪽인지 알 수 있습니다."),
             ("h", "레이어 카드"),
             ("p", "현재 페이지에 얹힌 개체 목록입니다. 목록에서 위에 있을수록 앞에 그려집니다(위 = 맨 앞)."),
             ("h", "상태 바"),
             ("p", "창 맨 아래에 파일 이름과 페이지 수가 늘 보이고, 그 옆에 방금 한 작업의 안내가 잠시 나타납니다."),
             ("tip", "창이 좁으면(화면 배율 125%·150% 포함) 패널이 자동으로 작아집니다. 속성 카드 아래에 "
                     "{chevron-down} 띠가 보이면 내용이 더 있다는 뜻이니 마우스 휠로 내려 보세요."),
         ]),
    dict(id="file", icon="open", title="열기와 저장",
         lead="PDF와 작업 파일(.pdfedit)을 열 수 있고, 저장은 목적에 따라 두 가지로 나뉩니다.",
         blocks=[
             ("h", "열기"),
             ("ul", ["**파일 → 열기…** 또는 [[Ctrl+O]]: PDF(.pdf)나 작업 파일(.pdfedit)을 엽니다.",
                     "**끌어다 놓기**: 탐색기에서 PDF나 작업 파일을 창으로 끌어다 놓으면 열립니다. 끄는 동안 페이지 "
                     "화면에 **놓으면 열립니다** 안내가 보입니다. PDF 여러 개를 한꺼번에 놓으면 파일 이름 순으로 첫 파일을 "
                     "열고, 나머지는 그 뒤에 이어 붙입니다.",
                     "문서를 편집하는 중이면 페이지 화면이 둘로 나뉩니다. **왼쪽 절반(열기)**에 놓으면 지금 문서를 닫고 "
                     "그 파일을 열고(저장하지 않은 변경이 있으면 먼저 묻습니다), **오른쪽 절반(페이지 추가)**에 놓으면 "
                     "지금 문서에 페이지를 넣습니다. 자세한 내용은 '페이지 편집' 장을 보세요.",
                     "여러 파일을 이어 붙여 연 문서는 첫 파일의 이름을 씁니다. [[Ctrl+S]]로 저장하면 첫 파일에 "
                     "덮어쓰니, 원본을 남기려면 **PDF로 저장**으로 새 이름을 정하세요.",
                     "**파일 → 새 PDF (빈 A4)**: 빈 페이지 1장짜리 새 문서를 만듭니다.",
                     "암호가 걸린 PDF는 열 때 비밀번호를 묻습니다. 저장한 PDF와 작업 파일에는 암호가 걸리지 않으니 "
                     "보관에 주의하세요."]),
             ("h", "두 가지 저장"),
             ("def", [("{save-pdf} PDF로 저장",
                       "레이어 개체를 페이지에 합쳐 일반 PDF로 저장합니다. 누구에게나 보낼 수 있지만, 합쳐진 개체는 "
                       "다시 고칠 수 없습니다. 저장할 이름을 묻는데, PDF를 열어 편집했다면 '원래이름_편집.pdf'를 제안합니다."),
                      ("{save-project} 작업파일 저장",
                       "원본 PDF와 레이어 정보(붙여넣은 이미지 포함)를 .pdfedit 파일 하나에 담습니다. "
                       "이 프로그램으로 다시 열면 모든 개체를 그대로 이어서 고칠 수 있습니다. "
                       "파일 메뉴에서는 **작업 파일(.pdfedit)로 저장… (레이어 유지)**입니다."),
                      ("{save} 저장 [[Ctrl+S]]",
                       "지금 파일에 바로 덮어씁니다. 작업 파일을 열었으면 작업 파일로 저장하고, PDF를 열었으면 개체를 합쳐 "
                       "그 PDF(원본)에 덮어씁니다. 원본을 남기려면 **PDF로 저장**으로 다른 이름을 쓰세요. "
                       "아직 이름이 없는 새 문서는 **PDF로 저장**처럼 저장할 이름을 묻습니다.")]),
             ("p", "작업 파일을 편집하는 중에 **PDF로 저장**을 누르면 PDF를 따로 내보내기만 하고, 작업 파일은 그대로 둡니다."),
             ("tip", "원본 PDF를 그대로 두고 싶으면 [[Ctrl+S]] 대신 **PDF로 저장**으로 새 이름을 정하세요. "
                     "보낼 PDF와 함께 작업 파일도 저장해 두면, 나중에 오타를 고칠 때 처음부터 다시 만들 필요가 없습니다."),
             ("h", "알아 두면 좋은 점"),
             ("ul", ["저장하지 않은 변경이 있으면 창 제목 앞에 별표(*)가 붙고, 창을 닫거나 다른 파일을 열 때 저장할지 묻습니다.",
                     "PDF에 넣는 글꼴은 실제로 쓴 글자만 담아 파일 크기를 줄입니다.",
                     "저장할 파일이 다른 프로그램(PDF 뷰어 등)에서 열려 있으면 저장할 수 없습니다. "
                     "그 프로그램을 닫거나 다른 이름으로 저장하세요."]),
         ]),
    dict(id="text", icon="text", title="텍스트",
         lead="페이지 위 원하는 자리에 바로 글을 입력합니다.",
         blocks=[
             ("h", "글 넣기"),
             ("ol", ["{text} 텍스트 도구를 고릅니다 [[T]].",
                     "글을 넣을 자리를 클릭하고 바로 입력합니다.",
                     "[[Enter]]는 줄바꿈, [[Ctrl+Enter]] 또는 바깥 클릭은 확정, [[Esc]]는 취소입니다."]),
             ("h", "글 고치기"),
             ("ul", ["선택 도구 {select}로 텍스트를 **더블클릭**하면 그 자리에서 내용을 고칩니다.",
                     "레이어 카드에서 텍스트 행을 더블클릭하거나, 행의 {more} → **내용 수정…**을 골라도 됩니다.",
                     "선택한 텍스트의 핸들을 끌면 **글자 크기**가 바뀝니다. 상자 크기는 글자 크기와 내용에 따라 "
                     "저절로 정해집니다."]),
             ("h", "텍스트 속성"),
             ("def", [("글꼴", "맑은 고딕 · 바탕 · 굴림 · 나눔고딕 · Arial 등 자주 쓰는 글꼴 가운데 PC에 있는 것과 "
                               "기본 영문 글꼴(Helvetica · Times · Courier)이 나옵니다. 목록에 없는 글꼴은 맨 아래 "
                               "**글꼴 파일 선택…**으로 글꼴 파일(.ttf · .ttc · .otf)을 직접 고르세요."),
                      ("크기 · 정렬", "크기는 pt 단위(4~300), 정렬은 왼쪽 · 가운데 · 오른쪽입니다."),
                      ("굵기", "보통 · 약간 굵게 · 굵게 · 아주 굵게"),
                      ("글자색 · 배경색", "색 동그라미를 누르거나 {plus}로 원하는 색을 직접 고릅니다. "
                                         "**배경 없음**을 켜면 배경색 없이 글자만 얹습니다.")]),
             ("tip", "고른 글꼴에 없는 글자(예: 영문 글꼴에 한글)가 있으면 맑은 고딕 같은 한글 글꼴로 자동으로 바꿔 넣습니다."),
         ]),
    dict(id="highlight", icon="highlighter", title="형광펜",
         lead="중요한 문장 위에 형광펜을 칠합니다.",
         blocks=[
             ("ol", ["{highlighter} 형광펜 도구를 고릅니다 [[M]].",
                     "칠할 곳을 드래그합니다. 글자 위를 드래그하면 글줄에 맞춰 칠해집니다."]),
             ("h", "형광펜 속성"),
             ("ul", ["**색상**: 노랑 · 연두 · 민트 · 하늘 · 분홍 · 주황 · 보라 · 회색, {plus}로 직접 고르기",
                     "**불투명도**: 10~100%. 낮출수록 아래 글자가 잘 보입니다."]),
         ]),
    dict(id="shape", icon="shape", title="도형",
         lead="사각형, 원, 화살표 같은 도형을 그립니다.",
         blocks=[
             ("ol", ["{shape} 도형 도구를 고릅니다 [[S]].",
                     "속성 카드의 **종류**에서 도형을 고릅니다: {rect} 사각형 · {rrect} 둥근 사각형 · {oval} 원 / 타원 · "
                     "{triangle} 삼각형 · {line} 직선 · {arrow} 화살표 · {darrow} 양쪽 화살표",
                     "페이지 위를 드래그해 그립니다. 직선과 화살표는 드래그를 시작한 곳에서 끝낸 곳까지 그려집니다."]),
             ("h", "도형 속성"),
             ("ul", ["**선 색 · 채우기**: 채우기는 '없음'(투명)이 기본입니다. 직선·화살표에는 채우기가 없습니다.",
                     "**선 두께**: 0.5~20pt",
                     "**불투명도**: 10~100%"]),
             ("tip", "같은 도형을 여러 개 이어서 그릴 때는 도구 레일의 {keep-tool} 연속 그리기를 켜 두세요."),
         ]),
    dict(id="image", icon="image", title="캡처 이미지 붙여넣기",
         lead="화면을 캡처해 바로 페이지에 붙입니다.",
         blocks=[
             ("ol", ["[[Win+Shift+S]](캡처 도구)나 [[PrtSc]]로 화면을 캡처합니다.",
                     "이 프로그램으로 돌아와 [[Ctrl+V]]를 누르면 현재 페이지에 이미지 개체로 붙습니다."]),
             ("ul", ["탐색기에서 복사한 그림 파일(png · jpg · bmp 등)도 [[Ctrl+V]]로 붙일 수 있습니다.",
                     "모서리 핸들로 크기를 바꾸면 가로세로 비율이 유지됩니다. 이미지는 위치 · 크기 · 순서만 바꿀 수 있습니다.",
                     "붙인 이미지는 작업 파일에 함께 저장됩니다."]),
             ("tip", "그림 파일을 새 페이지로 넣고 싶으면 페이지 패널의 {plus} → **이미지 추가**를 쓰세요."),
         ]),
    dict(id="edit", icon="select", title="개체 선택과 편집",
         lead="만든 개체는 언제든 다시 선택해서 옮기고 고칠 수 있습니다.",
         blocks=[
             ("ul", ["{select} 선택 도구 [[V]]로 개체를 클릭하면 선택됩니다. 레이어 카드에서 행을 클릭해도 됩니다.",
                     "드래그로 옮기고, 네모 핸들로 크기를 바꿉니다.",
                     "[[방향키]]로 1pt씩, [[Shift+방향키]]로 10pt씩 옮깁니다. 페이지 위에서 개체를 클릭해 선택했을 때 "
                     "동작하며, 레이어 목록에서는 방향키가 위아래 행으로 옮겨 갑니다.",
                     "속성 카드에서 바꾼 값은 선택한 개체에 바로 적용됩니다.",
                     "[[Esc]]로 선택을 풉니다."]),
             ("h", "복사 · 복제 · 삭제"),
             ("ul", ["[[Ctrl+C]] 복사, [[Ctrl+V]] 붙여넣기: 다른 페이지로 가서 붙일 수도 있습니다.",
                     "[[Ctrl+D]] 복제: 같은 개체를 하나 더 만듭니다.",
                     "[[Delete]] 삭제",
                     "레이어 {more} → **모든 페이지에 복사**: 로고나 '대외비' 문구처럼 모든 페이지의 같은 자리에 넣을 때 씁니다."]),
             ("h", "실행 취소"),
             ("p", "[[Ctrl+Z]] 또는 명령 바의 {undo}로 최근 작업을 40단계까지 되돌립니다. "
                   "페이지 삭제 · 회전 · 순서 변경도 되돌릴 수 있습니다. 되돌린 것을 다시 실행하는 기능은 없습니다."),
         ]),
    dict(id="layers", icon="layers", title="레이어",
         lead="레이어 카드는 현재 페이지에 얹힌 개체 목록입니다.",
         blocks=[
             ("ul", ["목록에서 위에 있을수록 앞에 그려집니다(위 = 맨 앞).",
                     "행의 {eye} 눈 아이콘으로 개체를 숨기거나 다시 보이게 합니다. "
                     "**숨긴 개체는 PDF로 저장할 때 빠집니다.**",
                     "행을 더블클릭하면 이름을 바꿉니다(텍스트는 내용 수정).",
                     "행의 {more}: 이름 변경 · 내용 수정 · 복사 · 붙여넣기 · 복제 · 모든 페이지에 복사 · 삭제"]),
             ("h", "아래 도구 줄"),
             ("p", "{move-up} 앞으로 · {move-down} 뒤로 · {bring-front} 맨 앞으로 · {send-back} 맨 뒤로 · "
                   "{duplicate} 복제 · {trash} 삭제 · {more} 더보기"),
         ]),
    dict(id="pages", icon="page-blank", title="페이지 편집",
         lead="왼쪽 페이지 패널에서 페이지를 추가 · 삭제 · 회전하고 순서를 바꿉니다.",
         blocks=[
             ("h", "페이지 고르기"),
             ("ul", ["썸네일 클릭: 그 페이지로 이동",
                     "[[Ctrl]]+클릭: 하나씩 더하거나 빼기, [[Shift]]+클릭: 범위로 고르기",
                     "목록을 클릭한 뒤 [[↑]] [[↓]]로 이동, [[Shift+↑]] [[Shift+↓]]로 범위 넓히기, "
                     "[[Home]] · [[End]]로 처음 · 끝 페이지"]),
             ("h", "고른 페이지 바꾸기"),
             ("ul", ["아래쪽 버튼: {rotate} 회전 90° · {move-up} 위로 · {move-down} 아래로 · {trash} 삭제 "
                     "(목록에서 [[Delete]]도 삭제)",
                     "{more} → **위치 이동…**: 고른 페이지를 원하는 위치(몇 번째)로 한 번에 옮깁니다."]),
             ("h", "페이지 추가 {plus}"),
             ("def", [("빈 페이지 추가", "고른 페이지 바로 뒤에 같은 크기의 빈 페이지를 넣습니다."),
                      ("이미지 추가", "고른 그림 파일마다 A4 크기(그림 방향에 맞춰 가로 또는 세로) 페이지를 만들어 "
                                    "고른 페이지 뒤에 넣습니다."),
                      ("PDF 삽입(선택 뒤)", "다른 PDF를 고른 페이지 뒤에 넣습니다. PDF를 하나만 고르면 가져올 페이지 "
                                          "범위(예: 1-3, 5)를 묻고, 비워 두면 전체를 넣습니다."),
                      ("PDF 붙이기(맨 끝)", "다른 PDF를 문서 맨 끝에 이어 붙입니다. 페이지 범위는 'PDF 삽입'처럼 "
                                          "고를 수 있습니다.")]),
             ("h", "끌어다 놓아 페이지 넣기"),
             ("p", "탐색기에서 PDF 파일을 끌어다 놓으면 메뉴를 거치지 않고 페이지를 넣을 수 있습니다. "
                   "넣을 자리는 놓는 곳으로 정합니다."),
             ("def", [("{file-pdf-insert} 페이지 목록에 놓기",
                       "썸네일 사이에 **파란 선**이 생기고, 놓으면 그 자리에 들어갑니다. 썸네일의 위쪽 절반이면 그 페이지 앞, "
                       "아래쪽 절반이면 그 뒤입니다. 목록 맨 위나 맨 아래 가장자리에 잠시 머무르면 목록이 저절로 "
                       "스크롤됩니다."),
                      ("페이지 화면 오른쪽 절반에 놓기",
                       "고른 페이지 바로 뒤에 들어갑니다(여러 페이지를 골랐으면 마지막 페이지 뒤).")]),
             ("ul", ["PDF 여러 개를 한꺼번에 놓으면 파일 이름 순(2, 10처럼 숫자도 크기 순)으로 차례로 들어갑니다.",
                     "끌어다 놓을 때는 페이지 범위를 묻지 않고 파일의 모든 페이지를 넣습니다. 일부만 넣으려면 "
                     "{plus} → **PDF 삽입(선택 뒤)**을 쓰세요.",
                     "넣은 페이지가 선택된 채로 남아, 바로 옮기거나 지울 수 있습니다. [[Ctrl+Z]] 한 번이면 "
                     "한꺼번에 넣은 페이지가 모두 빠집니다.",
                     "문서를 편집하는 중에는 페이지 목록이나 페이지 화면 위에 놓아야 합니다. 도구 레일 · 속성 카드 위에서는 "
                     "'놓을 수 없음' 표시가 나옵니다.",
                     "작업 파일(.pdfedit)은 페이지로 넣을 수 없어서, 작업 파일만 놓으면 페이지 목록이나 페이지 화면 "
                     "어디에 놓아도 열기로 처리합니다. PDF와 함께 놓으면 작업 파일은 빼고 PDF만 넣습니다."]),
         ]),
    dict(id="split", icon="split", title="분할 · 추출 · 병합",
         lead="문서를 여러 파일로 나누거나, 여러 PDF를 하나로 합칩니다.",
         blocks=[
             ("h", "분할 / 추출"),
             ("p", "**도구 → 분할 / 추출…**(또는 페이지 패널의 {more})에서 방법을 고르고 **실행**을 누릅니다. "
                   "레이어 개체는 나뉜 파일에 합쳐져 저장됩니다."),
             ("def", [("선택한 N페이지를 새 PDF 1개로 추출",
                       "페이지 패널에서 고른 페이지를 새 PDF 1개로 저장합니다. 기본 이름은 '원래이름_추출.pdf'입니다."),
                      ("페이지 범위별로 분할", "'1-3, 4-6, 7'처럼 적은 범위마다 파일을 하나씩 만듭니다."),
                      ("N쪽씩 분할", "정한 쪽수마다 나눕니다."),
                      ("1쪽씩 전부 분할", "모든 페이지를 한 장씩 나눕니다.")]),
             ("p", "범위·쪽수로 나눌 때는 저장할 폴더를 고르면 '원래이름_p1-3.pdf' 같은 이름으로 저장합니다."),
             ("h", "PDF 병합"),
             ("ol", ["**도구 → PDF 병합 (여러 파일 → 1개)…**을 엽니다. 편집 중인 문서가 있으면 "
                     "목록 맨 위에 레이어를 포함해 들어가 있습니다.",
                     "**파일 추가…**로 PDF를 넣고 **위로** · **아래로** 버튼으로 순서를 맞춥니다. "
                     "필요 없는 파일은 **제거**합니다. 파일이 2개 이상 있어야 합니다.",
                     "**병합하여 저장…**을 누르고 저장할 이름을 정합니다(기본 '병합.pdf'). 저장한 뒤 열어 볼지 묻습니다."]),
         ]),
    dict(id="view", icon="zoom", title="화면 보기",
         lead="페이지를 넘기고, 확대·축소하고, 화면을 움직이는 방법입니다.",
         blocks=[
             ("ul", ["**페이지 이동**: 명령 바의 {chevron-left} {chevron-right}, 번호 입력 후 [[Enter]], "
                     "[[PgUp]] · [[PgDn]], 썸네일 클릭",
                     "**확대 · 축소**: {zoom-out} {zoom-in}, [[Ctrl+휠]], 배율 목록(50~400%)",
                     "{fit-width} **너비 맞춤**: 페이지 폭을 화면 폭에 맞춥니다.",
                     "**스크롤**: 휠은 위아래, [[Shift+휠]]은 좌우. {hand} 화면 이동 도구 [[H]]나 "
                     "마우스 가운데 버튼으로 끌어서 움직일 수도 있습니다.",
                     "**좌표**: 상태 바 오른쪽에 마우스 위치가 pt 단위(x, y)로 나옵니다."]),
         ]),
    dict(id="keys", icon="keyboard", title="단축키",
         lead="자주 쓰는 단축키 모음입니다.",
         blocks=[
             ("keys", [("도구", [("[[V]]", "선택"), ("[[H]]", "화면 이동"), ("[[T]]", "텍스트"),
                                ("[[M]]", "형광펜"), ("[[S]]", "도형")]),
                       ("파일", [("[[Ctrl+O]]", "열기"), ("[[Ctrl+S]]", "저장")]),
                       ("편집", [("[[Ctrl+Z]]", "실행 취소"), ("[[Ctrl+C]]", "개체 복사"),
                                ("[[Ctrl+V]]", "붙여넣기 (개체 또는 캡처 이미지)"), ("[[Ctrl+D]]", "개체 복제"),
                                ("[[Delete]]", "개체 삭제 (페이지 목록에서는 페이지 삭제)"),
                                ("[[방향키]]", "개체 1pt 이동 (페이지 위에서 선택했을 때)"),
                                ("[[Shift+방향키]]", "개체 10pt 이동"), ("[[Esc]]", "선택 해제")]),
                       ("페이지 위에서 글 입력 중", [("[[Enter]]", "줄바꿈"), ("[[Ctrl+Enter]]", "입력 확정"),
                                             ("[[Esc]]", "입력 취소")]),
                       ("보기", [("[[PgUp]] [[PgDn]]", "이전 · 다음 페이지"), ("[[Ctrl+휠]]", "확대 · 축소"),
                                ("[[Shift+휠]]", "좌우 스크롤")]),
                       ("도움말", [("[[F1]]", "사용 설명서"), ("[[Ctrl+F]]", "설명서에서 찾기 (이 창에서)")])]),
             ("tip", "도구 단축키는 한글 입력 상태에서도 동작합니다. 글 입력 칸이나 페이지 위 입력 상자에 "
                     "커서가 있을 때는 단축키 대신 글자가 입력됩니다."),
         ]),
    dict(id="faq", icon="help", title="문제 해결",
         lead="자주 묻는 질문입니다.",
         blocks=[
             ("qa", [("PDF로 저장한 뒤 글자를 고칠 수 없어요.",
                      "PDF로 저장하면 개체가 페이지에 합쳐집니다. 고칠 일이 생길 것 같으면 **작업파일 저장**으로도 "
                      "저장해 두고, 그 파일을 열어 고친 뒤 다시 PDF로 저장하세요."),
                     ("V · H · T 같은 단축키가 동작하지 않아요.",
                      "페이지 위 입력 상자나 글 입력 칸에 커서가 있으면 글자로 입력됩니다. "
                      "페이지 바깥 회색 바탕을 한 번 클릭한 뒤 눌러 보세요."),
                     ("한/영 키를 눌러도 바뀌지 않아요.",
                      "도구 단축키가 한글 상태에서도 동작하도록, 글 입력 칸이 아닌 곳에 커서가 있을 때는 입력기를 "
                      "잠시 떼어 둡니다. 글 입력 상자나 입력 칸을 클릭한 뒤 한/영을 바꾸세요. 한글 입력은 그대로 됩니다."),
                     ("'선택한 글꼴이 입력한 글자를 지원하지 않습니다'라고 나와요.",
                      "고른 글꼴에도, 맑은 고딕 같은 한글 글꼴에도 없는 글자(일부 특수 문자 · 이모지)입니다. "
                      "그 글자를 빼거나 다른 글꼴을 고르세요."),
                     ("'다른 프로그램에서 열려 있어 저장할 수 없습니다'라고 나와요.",
                      "그 파일이 PDF 뷰어 같은 다른 프로그램에 열려 있습니다. 그 프로그램을 닫거나 다른 이름으로 저장하세요."),
                     ("PDF를 끌어다 놓았는데 아무 일도 없어요.",
                      "저장할 이름을 묻는 창, 분할 / 추출 창, 확인 메시지처럼 답을 기다리는 창이 열려 있는 동안에는 "
                      "놓을 수 없습니다(끄는 동안 금지 표시가 보입니다). 그 창을 닫고 다시 놓으세요. 문서를 편집하는 "
                      "중에는 페이지 목록이나 페이지 화면 위에 놓아야 합니다. 받는 파일은 PDF(.pdf)와 작업 파일(.pdfedit)뿐입니다. "
                      "프로그램을 **관리자 권한으로 실행**했다면 끄는 동안 안내가 보이지 않고, Windows 설정에 따라 "
                      "놓기가 막힐 수도 있습니다. 그럴 때는 [[Ctrl+O]]나 페이지 패널의 {plus}를 쓰세요."),
                     ("화면이 잘려 보여요.",
                      "작은 화면이나 화면 배율 125% · 150%에서는 패널이 자동으로 작아지고, 속성 카드는 휠로 스크롤됩니다. "
                      "창을 최대화하면 가장 넓게 쓸 수 있습니다."),
                     ("프로그램이 제대로 동작하는지 확인하고 싶어요.",
                      "프로그램 폴더에서 명령 프롬프트를 열고 \"JP-PDF EDITOR.exe\" --selftest 결과.txt 를 실행하세요. "
                      "몇 초 뒤 같은 폴더에 결과.txt가 생기며, 마지막 줄이 SELFTEST PASS면 정상입니다.")]),
         ]),
]

TOKEN = re.compile(r"\*\*(.+?)\*\*|\[\[(.+?)\]\]|\{([a-z][a-z0-9-]*)\}")
NAV_W = 236            # 왼쪽 목차 폭 (배율 100% 기준 px)
TEXT_MAX = 720         # 본문 한 줄 최대 폭 - 넓은 창에서는 가운데로 모은다
KEY_BG = "#EEF0F3"
HIT_BG = "#FEF08A"
CUR_BG = "#FACC15"
HIT_FG = "#92400E"     # 찾은 글자 (지금 결과가 아닌 것)
HIT_LINE = "#F59E0B"


def _strings(block):
    """블록 안의 글 전부 (점검용)"""
    _kind, data = block
    stack = [data]
    while stack:
        x = stack.pop()
        if isinstance(x, str):
            yield x
        else:
            stack.extend(x)


def used_icons():
    names = set()
    for sec in MANUAL:
        names.add(sec["icon"])
        texts = [sec["title"], sec.get("lead", "")]
        for b in sec["blocks"]:
            texts.extend(_strings(b))
        for s in texts:
            names.update(m.group(3) for m in TOKEN.finditer(s) if m.group(3))
    return names


def missing_icons():
    """(점검용) 설명서에 쓴 아이콘 중 jp_ui에 없는 것"""
    return sorted(n for n in used_icons() if n not in ui.ICONS)


def icon_jobs():
    """설명서 창이 그리는 (아이콘, 색, 크기) 전부 - 머리글 · 목차(보통/강조) · 장 제목 · 본문"""
    jobs = [("book", ui.ACCENT, 24), ("search", ui.MUTED, 16)]
    for sec in MANUAL:
        jobs += [(sec["icon"], ui.TEXT2, 18), (sec["icon"], ui.ACCENT, 18), (sec["icon"], ui.ACCENT, 26)]
    inline = set()
    for sec in MANUAL:
        for s in [sec.get("lead", "")] + [x for b in sec["blocks"] for x in _strings(b)]:
            inline.update(m.group(3) for m in TOKEN.finditer(s) if m.group(3))
    jobs += [(n, ui.TEXT2, 17) for n in sorted(inline)]
    return [j for j in jobs if j[0] in ui.ICONS]


def prewarm(widget, delay=500, chunk=3, gap=40):
    """프로그램이 한가할 때 설명서 아이콘을 몇 개씩 미리 그려 둔다 (처음 여는 시간을 줄인다)"""
    jobs = icon_jobs()

    def step():
        try:
            if not widget.winfo_exists():
                return
        except tk.TclError:
            return
        for _ in range(chunk):
            if not jobs:
                return
            ui.icon(*jobs.pop(0))
        widget.after(gap, step)

    widget.after(delay, step)


class _NavRow(tk.Canvas):
    """목차 한 줄: 아이콘 + 장 제목. 지금 읽는 장은 틴트 바탕 + 강조색"""

    def __init__(self, master, sec, command, bg):
        tk.Canvas.__init__(self, master, height=ui.px(36), width=1, bg=bg, highlightthickness=0, bd=0,
                           takefocus=0, cursor="hand2")
        self.sec, self.command = sec, command
        self.on = self.hover = False
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<ButtonRelease-1>", lambda e: self.command(self.sec["id"]))

    def _set_hover(self, on):
        self.hover = on
        self.draw()

    def set_on(self, on):
        if on != self.on:
            self.on = on
            self.draw()

    def draw(self):
        self.delete("all")
        W, H = self.winfo_width(), self.winfo_height()
        if W <= 2:
            return
        if self.on or self.hover:
            fill = ui.TINT if self.on else ui.HOVER
            self.create_image(0, 0, anchor="nw", image=ui.rrect(W, H, ui.px(6), fill))
        col = ui.ACCENT if self.on else ui.TEXT2
        self.create_image(ui.px(12), H // 2, anchor="w", image=ui.icon(self.sec["icon"], col, 18))
        self.create_text(ui.px(40), H // 2, anchor="w", text=self.sec["title"], font=ui.font(14, self.on),
                         fill=ui.ACCENT if self.on else ui.TEXT)


class ManualWindow(tk.Toplevel):
    """사용 설명서 창: 왼쪽 목차·찾기, 오른쪽 본문 (메인 창과 따로 움직이는 보통 창)"""

    def __init__(self, app, version=""):
        tk.Toplevel.__init__(self, app)
        self.withdraw()
        self.app = app
        self.title("사용 설명서 - %s" % APP)
        self.configure(bg=ui.PANEL)
        P = ui.px
        self.minsize(P(720), P(460))
        self._pin = None
        self._pin_first = None
        self._qjob = None
        self.hits, self.cur_hit = [], -1
        self.current = None
        self.painted_at = None                  # 본문이 처음 화면에 그려진 시각 (점검용)
        # 창 크기를 먼저 정하고 본문을 채운다 (1px 폭으로 줄바꿈 계산을 했다가 다시 하는 일이 없게)
        self.geometry("%dx%d+%d+%d" % self._initial_geometry())
        self._build_nav(version)
        tk.Frame(self, bg=ui.BORDER, width=1).pack(side="left", fill="y")
        self._build_body()
        self.bind("<Escape>", lambda e: self.close())
        for seq in ("<Control-f>", "<Control-F>"):
            self.bind(seq, self._focus_search)
        # 메인 창의 단축키(bind_all)가 설명서 창에서 일어나지 않게: 실행 취소·저장·열기
        for seq in ("<Control-z>", "<Control-Z>", "<Control-s>", "<Control-S>", "<Control-o>", "<Control-O>"):
            self.bind(seq, lambda e: "break")
        self.bind("<Destroy>", self._on_destroy)
        self.text.bind("<Expose>", self._on_paint, add="+")
        self.protocol("WM_DELETE_WINDOW", self.close)

    def _on_paint(self, _e):
        if self.painted_at is None:
            self.painted_at = time.time()

    def _initial_geometry(self):
        """처음 크기·위치: 1040x760(배율 반영, 화면보다 작게), 메인 창 가운데"""
        P = ui.px
        a = self.app
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w = min(P(1040), sw - P(60))
        h = min(P(760), sh - P(100))
        try:
            x = a.winfo_rootx() + (a.winfo_width() - w) // 2
            y = a.winfo_rooty() + max(0, (a.winfo_height() - h) // 3)
        except tk.TclError:
            x, y = (sw - w) // 2, (sh - h) // 3
        x = min(max(0, x), max(0, sw - w))
        y = min(max(0, y), max(0, sh - h - P(40)))
        return w, h, x, y

    def _on_destroy(self, e):
        if e.widget is self and self._qjob is not None:       # 메인 창과 함께 닫힐 때 예약된 찾기 취소
            try:
                self.after_cancel(self._qjob)
            except tk.TclError:
                pass
            self._qjob = None

    # ---------------------------------------------------------- 왼쪽: 제목 · 찾기 · 목차
    def _build_nav(self, version):
        P = ui.px
        nav = self.nav = tk.Frame(self, bg=ui.BG, width=P(NAV_W))
        nav.pack(side="left", fill="y")
        nav.pack_propagate(False)
        head = tk.Frame(nav, bg=ui.BG)
        head.pack(fill="x", padx=P(18), pady=(P(20), P(14)))
        tk.Label(head, image=ui.icon("book", ui.ACCENT, 24), bg=ui.BG, bd=0).pack(side="left")
        tt = tk.Frame(head, bg=ui.BG)
        tt.pack(side="left", padx=(P(10), 0))
        ui.label(tt, "사용 설명서", 16, True, bg=ui.BG).pack(anchor="w")
        ui.label(tt, APP + (" v" + version if version else ""), 12, fg=ui.TEXT2, bg=ui.BG).pack(anchor="w")
        box = self.search_box = ui.RoundPanel(nav, fill=ui.PANEL, stroke=ui.BORDER, radius=6,
                                              width=NAV_W - 32, height=36, bg=ui.BG)
        box.pack(padx=P(16), anchor="w")
        tk.Label(box.body, image=ui.icon("search", ui.MUTED, 16), bg=ui.PANEL, bd=0).pack(
            side="left", padx=(max(0, P(10) - box.inset), P(6)))
        self.q = tk.StringVar()
        e = self.search = tk.Entry(box.body, textvariable=self.q, bd=0, relief="flat", highlightthickness=0,
                                   bg=ui.PANEL, fg=ui.TEXT, insertbackground=ui.TEXT, font=ui.font(14),
                                   selectbackground=ui.TINT_B, selectforeground=ui.TEXT)
        e.pack(side="left", fill="x", expand=True, padx=(0, P(8)))
        self.ph = tk.Label(box.body, text="설명서에서 찾기", font=ui.font(14), fg=ui.MUTED, bg=ui.PANEL, bd=0,
                           cursor="xterm")
        self.ph.place(in_=e, x=0, rely=0.5, anchor="w")
        self.ph.bind("<Button-1>", lambda ev: e.focus_set())
        for w in (box, box.body):
            w.bind("<Button-1>", lambda ev: e.focus_set())
        e.bind("<FocusIn>", lambda ev: box.set_ring(True), add="+")
        e.bind("<FocusOut>", lambda ev: box.set_ring(False), add="+")
        e.bind("<Return>", lambda ev: (self.find_next(1), "break")[1])
        e.bind("<KP_Enter>", lambda ev: (self.find_next(1), "break")[1])
        e.bind("<Shift-Return>", lambda ev: (self.find_next(-1), "break")[1])
        e.bind("<Escape>", self._search_esc)
        e.bind("<Down>", lambda ev: (self.find_next(1), "break")[1])
        e.bind("<Up>", lambda ev: (self.find_next(-1), "break")[1])
        self.q.trace_add("write", lambda *_a: self._on_query())
        self.hits_lbl = ui.label(nav, "", 12, fg=ui.TEXT2, bg=ui.BG, anchor="w")
        self.hits_lbl.pack(fill="x", padx=P(18), pady=(P(6), P(6)))
        sf = self.nav_sf = ui.ScrollFrame(nav, bg=ui.BG, step=20)
        sf.pack(fill="both", expand=True, padx=P(10), pady=(0, P(12)))
        self.rows = {}
        for sec in MANUAL:
            r = _NavRow(sf.body, sec, self.goto, ui.BG)
            r.pack(fill="x", pady=(0, P(2)))
            self.rows[sec["id"]] = r
        sf.watch()

    # ---------------------------------------------------------- 오른쪽: 본문
    def _build_body(self):
        P = ui.px
        body = tk.Frame(self, bg=ui.PANEL)
        body.pack(side="left", fill="both", expand=True)
        t = self.text = tk.Text(body, wrap="word", bd=0, highlightthickness=0, relief="flat", bg=ui.PANEL,
                                fg=ui.TEXT, font=ui.font(14), padx=P(40), pady=P(28), cursor="arrow",
                                insertwidth=0, selectbackground=ui.TINT_B, selectforeground=ui.TEXT,
                                inactiveselectbackground=ui.TINT_B, width=1, height=1, takefocus=1,
                                spacing2=P(4))
        self.vsb = ui.Scrollbar(body, command=t.yview, bg=ui.PANEL)
        t.configure(yscrollcommand=self._yset)
        self.vsb.pack(side="right", fill="y")
        t.pack(side="left", fill="both", expand=True)
        self._tags()
        self.marks = []
        self.chips = []
        self.update_idletasks()             # 숨긴 창이라도 실제 크기가 정해진다 -> 처음부터 맞는 폭으로 줄바꿈
        self._apply_padx(t.winfo_width())
        self._fill()
        t.configure(state="disabled")
        t.bind("<Configure>", lambda e: self._apply_padx(e.width))
        moves = {"<Up>": ("units", -1), "<Down>": ("units", 1), "<Prior>": ("pages", -1), "<Next>": ("pages", 1),
                 "<space>": ("pages", 1), "<Shift-space>": ("pages", -1)}
        for seq, (what, n) in moves.items():
            t.bind(seq, lambda e, what=what, n=n: (t.yview_scroll(n * (3 if what == "units" else 1), what),
                                                   "break")[1])
        t.bind("<Home>", lambda e: (t.yview_moveto(0), "break")[1])
        t.bind("<End>", lambda e: (t.yview_moveto(1), "break")[1])
        t.bind("<Control-Home>", lambda e: (t.yview_moveto(0), "break")[1])
        t.bind("<Control-End>", lambda e: (t.yview_moveto(1), "break")[1])
        t.bind("<Button-1>", lambda e: t.focus_set(), add="+")
        t.bind("<MouseWheel>", self._wheel)      # 휠 한 칸 = 3줄 (Tk 8.6·9 같은 속도)

    def _wheel(self, e):
        n = ui.wheel_units(self.text, e)
        if n:
            self.text.yview_scroll(-n * 3, "units")
        return "break"

    def _tags(self):
        P = ui.px
        t = self.text
        tc = t.tag_configure
        tc("h1", font=ui.font(24, True), foreground=ui.TEXT, spacing1=P(44), spacing3=P(8))
        tc("first", spacing1=0)
        tc("lead", font=ui.font(15), foreground=ui.TEXT2, spacing3=P(14), spacing2=P(5))
        tc("h2", font=ui.font(17, True), foreground=ui.TEXT, spacing1=P(22), spacing3=P(8))
        tc("p", spacing3=P(10))
        tc("li", lmargin1=P(4), lmargin2=P(28), tabs=(P(28),), spacing3=P(7))
        tc("lastli", spacing3=P(12))
        tc("mark", foreground=ui.ACCENT, font=ui.font(14, True))
        tc("dt", font=ui.font(14, True), spacing1=P(10), spacing3=P(3), lmargin1=P(4), lmargin2=P(4))
        tc("dd", lmargin1=P(4), lmargin2=P(4), spacing3=P(6), foreground=ui.TEXT2)
        tc("tip", background=ui.TINT, lmargin1=P(18), lmargin2=P(54), tabs=(P(54),), rmargin=P(18),
           spacing1=P(12), spacing3=P(12))
        try:                                    # Tk 8.6.6 이상: 여백까지 칠해 상자처럼
            tc("tip", lmargincolor=ui.TINT, rmargincolor=ui.TINT)
        except tk.TclError:
            pass
        tc("tiplbl", foreground=ui.ACCENT, font=ui.font(14, True))
        tc("q", font=ui.font(15, True), spacing1=P(18), spacing3=P(4), lmargin1=P(4), lmargin2=P(32),
           tabs=(P(32),))
        tc("a", lmargin1=P(4), lmargin2=P(32), tabs=(P(32),), spacing3=P(4))
        tc("kgroup", font=ui.font(13, True), foreground=ui.TEXT2, spacing1=P(18), spacing3=P(6))
        tc("krow", tabs=(P(190),), lmargin1=P(4), lmargin2=P(190), spacing1=P(3), spacing3=P(3))
        tc("b", font=ui.font(14, True))
        tc("keytxt", elide=True)
        # 찾은 곳: 태그 배경은 줄 간격까지 칠해 높이가 들쭉날쭉하므로, 나머지는 밑줄 + 글자색,
        # 지금 결과만 배경색으로 칠한다
        tc("hit", foreground=HIT_FG, underline=True)
        try:
            tc("hit", underlinefg=HIT_LINE)
        except tk.TclError:                     # 밑줄 색을 못 정하는 오래된 Tk
            pass
        tc("cur", background=CUR_BG, foreground=ui.TEXT, underline=False)

    def _inline(self, s, tags):
        """한 줄 글 넣기: **굵게** / [[키]] / {아이콘} 처리"""
        t = self.text
        pos = 0
        for m in TOKEN.finditer(s):
            if m.start() > pos:
                t.insert("end", s[pos:m.start()], tags)
            b, k, ic = m.groups()
            if b:
                t.insert("end", b, tags + ("b",))
            elif k:
                self._chip(k, tags)
            else:
                idx = t.index("end-1c")
                t.image_create(idx, image=ui.icon(ic, ui.TEXT2, 17), align="center", padx=ui.px(1))
                for tg in tags:
                    t.tag_add(tg, idx)
            pos = m.end()
        if pos < len(s):
            t.insert("end", s[pos:], tags)

    def _chip(self, k, tags):
        """키 모양: 테두리 있는 작은 라벨 (줄 간격과 상관없이 같은 높이).
        바로 뒤에 같은 글을 숨겨 넣어 찾기·복사가 되게 한다"""
        t = self.text
        lbl = tk.Label(t, text=k, font=ui.font(12), bg=KEY_BG, fg=ui.TEXT, bd=0, padx=ui.px(5), pady=0,
                       highlightthickness=1, highlightbackground=ui.STRONG, highlightcolor=ui.STRONG,
                       takefocus=0, cursor="arrow")
        lbl.bind("<MouseWheel>", self._wheel)
        lbl.bind("<Button-1>", lambda e: t.focus_set())
        idx = t.index("end-1c")
        t.window_create(idx, window=lbl, align="center", padx=ui.px(2))
        for tg in tags:
            t.tag_add(tg, idx)
        t.insert("end", k, tags + ("keytxt",))
        self.chips.append(lbl)

    def _chip_at(self, index):
        """숨긴 키 글 위치 -> 그 키 라벨 (아니면 None)"""
        t = self.text
        if "keytxt" not in t.tag_names(index):
            return None
        r = t.tag_prevrange("keytxt", index + "+1c")
        if not r:
            return None
        try:
            return t.nametowidget(t.window_cget(r[0] + "-1c", "window"))
        except (tk.TclError, KeyError):
            return None

    def _line(self, s, tags):
        self._inline(s, tags)
        self.text.insert("end", "\n", tags)

    def _fill(self):
        t = self.text
        for n, sec in enumerate(MANUAL):
            mk = "sec_" + sec["id"]
            t.mark_set(mk, "end-1c")
            t.mark_gravity(mk, "left")
            self.marks.append((sec["id"], mk))
            h = ("h1", "first") if n == 0 else ("h1",)
            idx = t.index("end-1c")
            t.image_create(idx, image=ui.icon(sec["icon"], ui.ACCENT, 26), align="center")
            for tg in h:
                t.tag_add(tg, idx)
            t.insert("end", "  " + sec["title"] + "\n", h)
            if sec.get("lead"):
                self._line(sec["lead"], ("lead",))
            for kind, data in sec["blocks"]:
                getattr(self, "_b_" + kind)(data)
        t.insert("end", "\n", ("p",))

    # 블록 종류별 넣기
    def _b_h(self, s):
        self._line(s, ("h2",))

    def _b_p(self, s):
        self._line(s, ("p",))

    def _list(self, items, marker):
        for i, it in enumerate(items):
            tags = ("li", "lastli") if i == len(items) - 1 else ("li",)
            self.text.insert("end", marker(i) + "\t", tags + ("mark",))
            self._line(it, tags)

    def _b_ul(self, items):
        self._list(items, lambda i: "•")

    def _b_ol(self, items):
        self._list(items, lambda i: "%d." % (i + 1))

    def _b_def(self, items):
        for term, desc in items:
            self._line(term, ("dt",))
            self._line(desc, ("dd",))
        self.text.insert("end", "\n", ("p",))

    def _b_tip(self, s):
        self.text.insert("end", "팁\t", ("tip", "tiplbl"))      # 둘째 줄도 본문 시작 위치에 맞춘다
        self._line(s, ("tip",))
        self.text.insert("end", "\n", ("p",))

    def _b_qa(self, items):
        for q, a in items:
            self.text.insert("end", "Q.\t", ("q", "mark"))
            self._line(q, ("q",))
            self.text.insert("end", "\t", ("a",))
            self._line(a, ("a",))

    def _b_keys(self, groups):
        for name, rows in groups:
            self._line(name, ("kgroup",))
            for key, desc in rows:
                self._inline(key, ("krow",))
                self.text.insert("end", "\t", ("krow",))
                self._line(desc, ("krow",))
        self.text.insert("end", "\n", ("p",))          # 표 뒤 팁 상자와 띄우기

    # ---------------------------------------------------------- 이동 · 목차 표시
    def _apply_padx(self, width):
        """넓은 창에서는 본문 줄 폭을 TEXT_MAX로 두고 가운데로 (padx가 바뀔 때만 다시 배치)"""
        P = ui.px
        if width <= 2:
            return
        pad = max(P(40), (width - P(TEXT_MAX)) // 2)
        if int(self.text.cget("padx")) != pad:
            self.text.configure(padx=pad)

    def goto(self, sid):
        """목차 클릭: 그 장의 제목을 맨 위로"""
        mk = "sec_" + sid
        if mk not in self.text.mark_names():
            return
        self._pin, self._pin_first = sid, None
        self.text.yview(mk)
        self._set_nav(sid)

    def _yset(self, first, last):
        self.vsb.set(first, last)
        if not self.marks:                      # 아직 본문을 채우는 중
            return
        f = float(first)
        if self._pin is not None:               # 목차로 옮긴 직후: 문서 끝 장이라 맨 위까지 못 와도 그 장 표시
            if self._pin_first is None:
                self._pin_first = f
                return
            if abs(f - self._pin_first) < 1e-6:
                return
            self._pin = None
        self._set_nav(self.section_at_top(at_end=f > 0 and float(last) >= 0.999))

    def section_at_top(self, at_end=False):
        """지금 읽는 장: 화면 위쪽에 걸친 장. 문서 끝까지 내렸으면(at_end) 화면에 제목이 보이는 마지막 장"""
        t = self.text
        try:
            y = t.winfo_height() - 1 if at_end else ui.px(60)
            idx = t.index("@0,%d" % max(0, y))
        except tk.TclError:
            return self.marks[0][0]
        cur = self.marks[0][0]
        for sid, mk in self.marks:
            if t.compare(mk, "<=", idx):
                cur = sid
            else:
                break
        return cur

    def _set_nav(self, sid):
        if sid == self.current:
            return
        self.current = sid
        for k, r in self.rows.items():
            r.set_on(k == sid)
        self._nav_see(sid)

    def _nav_see(self, sid):
        """목차가 스크롤되는 작은 창: 강조된 줄이 목차 안에 보이게"""
        sf = self.nav_sf
        if not sf.need:
            return
        r, c = self.rows[sid], sf.canvas
        try:
            view = c.winfo_height() - (sf.more_h if sf.more_shown else 0)
            y0 = r.winfo_y()
            y1 = y0 + r.winfo_height()
            top = c.canvasy(0)
        except tk.TclError:
            return
        try:
            inc = max(1, int(float(c.cget("yscrollincrement"))))
        except (tk.TclError, ValueError):
            inc = 1
        # 캔버스는 스크롤 단위의 배수 위치에만 멈추므로 단위 수로 움직인다 (위로는 내림, 아래로는 올림)
        if y0 < top:
            c.yview_scroll(-int(top - y0) // inc, "units")          # 음수 나눗셈 내림 = 올라갈 칸 수 올림
        elif y1 > top + view:
            c.yview_scroll(-(-int(y1 - (top + view) + ui.px(2)) // inc), "units")

    # ---------------------------------------------------------- 찾기
    def _focus_search(self, _e=None):
        self.search.focus_set()
        self.search.select_range(0, "end")
        return "break"

    def _search_esc(self, _e=None):
        if self.q.get():
            self.q.set("")
            return "break"
        return None                             # 빈 칸이면 창 닫기 (창의 Esc)

    def _on_query(self):
        if self.q.get():
            self.ph.place_forget()
        else:
            self.ph.place(in_=self.search, x=0, rely=0.5, anchor="w")
        if self._qjob is not None:
            self.after_cancel(self._qjob)
        self._qjob = self.after(150, self.run_query)

    def run_query(self):
        """찾는 글을 모두 노랗게 칠하고 첫 번째로 이동"""
        if self._qjob is not None:
            self.after_cancel(self._qjob)
            self._qjob = None
        t = self.text
        t.tag_remove("hit", "1.0", "end")
        t.tag_remove("cur", "1.0", "end")
        for lbl in self.chips:
            lbl.configure(bg=KEY_BG)
        q = self.q.get().strip()
        self.hits, self.cur_hit = [], -1
        if not q:
            self.hits_lbl.configure(text="")
            return
        cnt = tk.IntVar()
        idx = "1.0"
        while True:                             # 키 칩 글(숨긴 글)까지 찾는다
            idx = t.search(q, idx, stopindex="end", nocase=True, count=cnt, elide=True)
            if not idx or not cnt.get():
                break
            end = "%s+%dc" % (idx, cnt.get())
            t.tag_add("hit", idx, end)
            chip = self._chip_at(idx)
            if chip is not None:
                chip.configure(bg=HIT_BG)
            self.hits.append((idx, end, chip))
            idx = end
        if not self.hits:
            self.hits_lbl.configure(text="찾는 내용이 없습니다")
            return
        self.find_next(1)

    def find_next(self, d=1):
        if self._qjob is not None:              # 아직 안 찾았으면 지금 찾기
            self.run_query()
            return
        if not self.hits:
            return
        t = self.text
        t.tag_remove("cur", "1.0", "end")
        if 0 <= self.cur_hit < len(self.hits) and self.hits[self.cur_hit][2] is not None:
            self.hits[self.cur_hit][2].configure(bg=HIT_BG)
        self.cur_hit = (self.cur_hit + d) % len(self.hits)
        a, b, chip = self.hits[self.cur_hit]
        t.tag_add("cur", a, b)
        if chip is not None:
            chip.configure(bg=CUR_BG)
        self._pin = None
        t.see(a)
        self.hits_lbl.configure(text="%d / %d건 · Enter = 다음" % (self.cur_hit + 1, len(self.hits)))

    # ---------------------------------------------------------- 열기 · 닫기
    def show(self, section=None):
        """(크기·위치는 만들 때 정했다) 보이기 + 장 이동 + 초점"""
        self.deiconify()
        self.lift()
        self.goto(section or MANUAL[0]["id"])
        self.after_idle(self._take_focus)

    def _take_focus(self):
        try:
            self.focus_force()
            self.text.focus_set()
        except tk.TclError:
            pass

    def close(self):
        if self._qjob is not None:
            self.after_cancel(self._qjob)
            self._qjob = None
        if getattr(self.app, "_manual", None) is self:
            self.app._manual = None
        self.destroy()


def open_manual(app, section=None, version=""):
    """설명서 창 열기 (이미 열려 있으면 앞으로 가져오기)"""
    w = getattr(app, "_manual", None)
    try:
        alive = w is not None and bool(w.winfo_exists())
    except tk.TclError:
        alive = False
    if alive:
        if w.state() == "iconic":
            w.deiconify()
        w.lift()
        if section:
            w.goto(section)
        w.after_idle(w._take_focus)
        return w
    w = app._manual = ManualWindow(app, version)
    w.show(section)
    return w
