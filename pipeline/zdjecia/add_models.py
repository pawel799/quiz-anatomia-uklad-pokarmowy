# PRZESTARZAŁE (r9): ann.json poprawiony ręcznie w review (notes_r8/ops.json + review_apply.py). Nie uruchamiać – nadpisałby poprawki.
import sys; sys.exit("add_models.py jest przestarzały – patrz notes_r8/review.md")
import json
A = json.load(open('ann.json', encoding='utf-8'))
def I(name, x, y, syn=None):
    d = {'name': name, 'x': x, 'y': y}
    if syn: d['syn'] = syn
    return d
M = {}
M['k13_strefa_E'] = dict(section='nefron', cover=[], items=[
  I('Kłębuszek nerkowy', 440, 530),
  I('Torebka Bowmana', 380, 500),
  I('Tętniczka doprowadzająca', 555, 462),
  I('Kanalik kręty bliższy', 333, 555),
  I('Kanalik kręty dalszy', 560, 540),
  I('Kanalik prosty bliższy', 400, 700),
  I('Odcinek cienki kanalika', 400, 1000),
  I('Kanalik prosty dalszy', 481, 905),
  I('Rąbek szczoteczkowy', 600, 768),
  I('Kanalik dalszy', 585, 880),
  I('Odcinek cienki kanalika', 578, 1030),
])
M['nerka_model_kora'] = dict(section='nefron', cover=[], items=[
  I('Kłębuszek nerkowy', 625, 545),
  I('Torebka Bowmana', 560, 600),
  I('Kanalik kręty bliższy', 480, 610),
  I('Kanalik prosty bliższy', 560, 800),
  I('Odcinek cienki kanalika', 548, 1060),
  I('Rąbek szczoteczkowy', 745, 800),
  I('Kanalik dalszy', 690, 915),
  I('Odcinek cienki kanalika', 675, 1085),
  I('Kora nerki', 375, 560),
  I('Rdzeń nerki (piramidy nerkowe)', 410, 800),
])
M['nefron_model_blok'] = dict(section='nefron', cover=[], items=[
  I('Kora nerki', 575, 245),
  I('Rdzeń nerki (piramidy nerkowe)', 690, 320),
  I('Rdzeń nerki (piramidy nerkowe)', 520, 330),
  I('Słup nerkowy', 640, 305),
  I('Kielich nerkowy mniejszy', 640, 372),
  I('Miedniczka nerkowa', 565, 372),
  I('Zatoka nerkowa', 495, 400),
  I('Tętnica nerkowa', 662, 405),
  I('Żyła nerkowa', 745, 420),
  I('Moczowód', 600, 525),
  I('Torebka włóknista nerki', 812, 300),
  # środkowa tablica – kora i rdzeń z kanalikami
  I('Ciałko nerkowe', 725, 672),
  I('Kanalik kręty bliższy', 770, 720),
  I('Odcinek cienki kanalika', 450, 760),
  I('Naczynia proste', 380, 930),
  I('Tętnica łukowata', 640, 875),
  I('Żyła łukowata', 610, 905),
  I('Naczynia włosowate', 760, 955),
  # dolny model – ciałko nerkowe (powiększenie)
  I('Kłębuszek nerkowy', 610, 1300),
  I('Torebka Bowmana', 480, 1360),
  I('Kanalik bliższy', 380, 1300),
])
M['nerka_model_przekroj'] = dict(section='nerka', cover=[], items=[
  I('Kora nerki', 330, 490),
  I('Promienie rdzeniowe', 315, 600),
  I('Ciałko nerkowe', 475, 585),
  I('Ciałko nerkowe', 570, 630),
  I('Tętnica łukowata', 622, 705),
  I('Kora nerki', 300, 880),
  I('Rdzeń nerki (piramidy nerkowe)', 370, 860),
  I('Rdzeń nerki (piramidy nerkowe)', 420, 840),
  I('Brodawka nerkowa', 420, 905),
  I('Słup nerkowy', 360, 960),
  I('Kielich nerkowy mniejszy', 435, 975),
  I('Miedniczka nerkowa', 500, 945),
])
M['nefron_model_tablica'] = dict(section='nefron', cover=[], items=[
  I('Kora nerki', 300, 430),
  I('Ciałko nerkowe', 360, 395),
  I('Rdzeń nerki (piramidy nerkowe)', 310, 760),
  I('Kanaliki zbiorcze', 330, 800),
  I('Tętnica łukowata', 450, 605),
  I('Żyła łukowata', 520, 615),
  I('Ciałko nerkowe', 630, 375),
  I('Kłębuszek nerkowy', 540, 435),
  I('Kanalik kręty bliższy', 485, 455),
  I('Kanalik prosty bliższy', 490, 680),
  I('Kanaliki zbiorcze', 545, 965),
  I('Kanalik prosty dalszy', 650, 850),
  I('Kanalik kręty dalszy', 615, 475),
  I('Kanaliki zbiorcze', 570, 345),
  # prawy panel – powiększony nefron
  I('Torebka Bowmana', 800, 520),
  I('Kanalik kręty bliższy', 830, 590),
  I('Kanalik kręty dalszy', 920, 470),
  I('Naczynia włosowate', 840, 900),
])
M['retro_model'] = dict(section='moczowy', cover=[], items=[
  I('Nerka prawa', 340, 480),
  I('Nerka lewa', 650, 470),
  I('Nadnercze prawe', 415, 375),
  I('Nadnercze lewe', 590, 345),
  I('Aorta – część brzuszna', 535, 530),
  I('Żyła główna dolna', 440, 400),
  I('Tętnica nerkowa', 600, 435),
  I('Żyła nerkowa', 520, 455),
  I('Moczowód', 400, 650),
  I('Moczowód', 610, 640),
])
M['pecherz_model_polowki'] = dict(section='pecherz', cover=[], items=[
  I('Błona śluzowa pęcherza (fałdy)', 560, 540),
  I('Błona mięśniowa pęcherza', 300, 450),
  I('Trzon pęcherza', 470, 470),
  I('Gruczoł krokowy', 440, 715),
  I('Cewka moczowa – część sterczowa', 525, 735),
  I('Moczowód', 860, 490),
  I('Błona śluzowa pęcherza (fałdy)', 1280, 470),
  I('Błona mięśniowa pęcherza', 1300, 360),
])
M['pecherz_model_3b'] = dict(section='pecherz', cover=[], items=[
  I('Błona śluzowa pęcherza (fałdy)', 590, 770),
  I('Trójkąt pęcherza', 600, 860),
  I('Ujście moczowodu', 405, 640),
  I('Ujście moczowodu', 720, 610),
  I('Moczowód', 480, 490),
  I('Moczowód', 710, 490),
  I('Ujście wewnętrzne cewki moczowej', 600, 935),
  I('Cewka moczowa', 600, 1030),
  I('Błona mięśniowa pęcherza', 350, 800),
])
M['serce_model'] = dict(section='serce', cover=[], items=[
  I('Przedsionek lewy', 820, 680),
])
M['serce_model_przod'] = dict(section='serce', cover=[], items=[
  I('Aorta', 580, 450),
  I('Żyła główna górna', 725, 460),
  I('Żyły płucne', 450, 525),
  I('Przedsionek lewy', 440, 620),
  I('Przedsionek prawy', 740, 640),
  I('Tętnice wieńcowe', 650, 745),
  I('Komora lewa', 540, 880),
  I('Komora prawa', 730, 1000),
])
M['serce_model_przekroj'] = dict(section='serce', cover=[], items=[
  I('Żyła główna górna', 520, 300),
  I('Aorta', 700, 420),
  I('Przedsionek prawy', 350, 750),
  I('Przedsionek lewy', 790, 650),
  I('Komora prawa', 340, 1050),
  I('Przegroda międzykomorowa', 490, 1150),
  I('Komora lewa', 640, 1080),
  I('Mięśnie brodawkowate', 665, 1010),
])
M['zenski_model_reka'] = dict(section='zenski', cover=[], items=[
  I('Trzon macicy', 360, 850),
  I('Błona śluzowa macicy', 462, 872),
  I('Szyjka macicy', 440, 1050),
  I('Pęcherz moczowy', 578, 868),
  I('Cewka moczowa', 600, 1010),
  I('Pochwa', 675, 905),
  I('Odbytnica', 765, 880),
])
M['zenski_model_miednica'] = dict(section='zenski', cover=[], items=[
])
M['zenski_model_przekroj'] = dict(section='zenski', cover=[], items=[
  I('Trzon macicy', 960, 300),
  I('Płód', 880, 400, ['dziecko']),
  I('Pęcherz moczowy', 650, 770),
  I('Pochwa', 700, 940),
  I('Naczynia biodrowe zewnętrzne', 640, 330),
  I('Odbytnica', 1170, 620),
  I('Kość krzyżowa', 1230, 400, ['kość krzyżowa', 'krzyżowa']),
])
M['meski_model_miednica'] = dict(section='meski', cover=[], items=[
])
M['meski_model_reka'] = dict(section='meski', cover=[], items=[
  I('Prącie', 840, 500),
  I('Ciało jamiste prącia', 860, 420),
  I('Ciało gąbczaste prącia', 780, 640),
  I('Cewka moczowa', 845, 560),
  I('Jądro', 800, 790),
  I('Moszna', 790, 905),
])
M['meski_model_reka2'] = dict(section='meski', cover=[], items=[
  I('Prącie', 620, 620),
  I('Jądro', 490, 840),
  I('Ciało jamiste prącia', 800, 640),
  I('Cewka moczowa', 735, 800),
  I('Moszna', 690, 905),
])
M['meski_model_reka3'] = dict(section='meski', cover=[], items=[
  I('Jądro', 640, 1040),
  I('Prącie', 780, 880),
])
M['zenski_model_miednica'] = dict(section='zenski', cover=[], items=[
  I('Naczynia biodrowe zewnętrzne', 340, 800),
  I('Kość łonowa', 470, 960),
])
M['meski_model_miednica'] = dict(section='meski', cover=[], items=[
  I('Naczynia biodrowe zewnętrzne', 820, 850),
  I('Kość łonowa', 560, 1110),
])
for k, v in M.items(): A[k] = v
json.dump(A, open('ann.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(A))
