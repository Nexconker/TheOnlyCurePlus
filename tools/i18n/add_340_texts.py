"""Textos de la 3.4.0 (muleta improvisada y rehabilitación) en los 11 idiomas. Uso: python add_340_texts.py [carpeta media]"""
import os, sys, json
MEDIA = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"
K = [("ItemName", "TOC.CrutchBranch"), ("Recipes", "Craft_CrutchBranch"), ("IG_UI", "IGUI_TOC_CrutchBroke"), ("IG_UI", "IGUI_TOC_CrutchCreaks"),
     ("IG_UI", "IGUI_TOC_HP_Rehab"), ("IG_UI", "IGUI_TOC_Rehab_Start"), ("IG_UI", "IGUI_TOC_Rehab_LegRun"), ("IG_UI", "IGUI_TOC_Rehab_LegSprint"), ("IG_UI", "IGUI_TOC_Rehab_ArmHalf"), ("IG_UI", "IGUI_TOC_Rehab_Done"),
     ("ContextMenu", "ContextMenu_TOC_Rehab"), ("Tooltip", "Tooltip_TOC_Rehab"), ("Tooltip", "Tooltip_TOC_Rehab_Done"), ("Tooltip", "Tooltip_TOC_Rehab_Shock"), ("Tooltip", "Tooltip_TOC_Rehab_NeedProst"),
     ("Tooltip", "Tooltip_TOC_Rehab_Wait"), ("Tooltip", "Tooltip_TOC_Rehab_Tired"), ("Tooltip", "Tooltip_TOC_Rehab_Vehicle"), ("Sandbox", "Sandbox_TOC_RehabDays"), ("Sandbox", "Sandbox_TOC_RehabDays_tooltip")]
T = {
"EN": ["Improvised Crutch", "Make Improvised Crutch", "The crutch broke!", "This crutch is about to give way.",
 "Rehabilitation:", "This prosthesis feels clumsy. I need time and exercise to get used to it.", "I can run with this leg now.", "I can sprint again.", "I am getting the hang of this arm.", "The prosthesis feels like part of me.",
 "Rehabilitation exercises", "Get used to the prosthesis faster. Costs stamina and hurts a little.", "Already fully rehabilitated", "Not while in shock", "The stump is ready: it needs a prosthesis to go on",
 "The limb has to rest: %1 h left", "Too tired to exercise", "Not inside a vehicle", "Rehabilitation (days)", "Days of wearing a new prosthesis until it stops being clumsy. Exercises from the health panel make it shorter. 0 = off, prostheses work fully from the start."],
"ES": ["Muleta improvisada", "Hacer muleta improvisada", "¡Se rompió la muleta!", "Esta muleta está a punto de ceder.",
 "Rehabilitación:", "Esta prótesis se siente torpe. Necesito tiempo y ejercicio para acostumbrarme.", "Ya puedo correr con esta pierna.", "Ya puedo esprintar otra vez.", "Ya le voy cogiendo el truco a este brazo.", "La prótesis ya es parte de mí.",
 "Ejercicios de rehabilitación", "Acostumbrarse antes a la prótesis. Cansa y duele un poco.", "Rehabilitación completa", "No durante el shock", "El muñón está listo: hace falta una prótesis para seguir",
 "La extremidad tiene que descansar: faltan %1 h", "Demasiado cansancio para hacer ejercicio", "No dentro de un vehículo", "Rehabilitación (días)", "Días llevando una prótesis nueva hasta que deja de ser torpe. Los ejercicios del panel de salud lo acortan. 0 = desactivado, las prótesis funcionan del todo desde el principio."],
"DE": ["Behelfskrücke", "Baue Behelfskrücke", "Die Krücke ist zerbrochen!", "Diese Krücke gibt gleich nach.",
 "Rehabilitation:", "Diese Prothese fühlt sich unbeholfen an. Ich brauche Zeit und Übung, um mich daran zu gewöhnen.", "Mit diesem Bein kann ich jetzt laufen.", "Ich kann wieder sprinten.", "Langsam habe ich den Dreh mit diesem Arm raus.", "Die Prothese fühlt sich an wie ein Teil von mir.",
 "Rehabilitationsübungen", "Schneller an die Prothese gewöhnen. Kostet Ausdauer und tut etwas weh.", "Bereits vollständig rehabilitiert", "Nicht im Schockzustand", "Der Stumpf ist bereit: Zum Weitermachen wird eine Prothese benötigt",
 "Die Gliedmaße muss ruhen: noch %1 Std.", "Zu erschöpft zum Üben", "Nicht in einem Fahrzeug", "Rehabilitation (Tage)", "Tage, die eine neue Prothese getragen werden muss, bis sie nicht mehr unbeholfen ist. Übungen im Gesundheitsfenster verkürzen die Zeit. 0 = aus, Prothesen funktionieren von Anfang an voll."],
"FR": ["Béquille improvisée", "Fabriquer une béquille improvisée", "La béquille s'est cassée !", "Cette béquille est sur le point de céder.",
 "Rééducation :", "Cette prothèse me rend maladroit. Il me faut du temps et de l'exercice pour m'y habituer.", "Je peux courir avec cette jambe maintenant.", "Je peux de nouveau sprinter.", "Je commence à maîtriser ce bras.", "La prothèse fait maintenant partie de moi.",
 "Exercices de rééducation", "S'habituer plus vite à la prothèse. Fatigue et fait un peu mal.", "Rééducation déjà terminée", "Pas en état de choc", "Le moignon est prêt : il faut une prothèse pour continuer",
 "Le membre doit se reposer : encore %1 h", "Trop de fatigue pour faire de l'exercice", "Pas dans un véhicule", "Rééducation (jours)", "Jours à porter une nouvelle prothèse avant qu'elle ne soit plus maladroite. Les exercices du panneau de santé raccourcissent ce délai. 0 = désactivé, les prothèses fonctionnent pleinement dès le début."],
"IT": ["Stampella improvvisata", "Fabbrica stampella improvvisata", "La stampella si è rotta!", "Questa stampella sta per cedere.",
 "Riabilitazione:", "Questa protesi è goffa. Mi servono tempo ed esercizio per abituarmi.", "Ora posso correre con questa gamba.", "Posso di nuovo scattare.", "Comincio a prendere la mano con questo braccio.", "La protesi ormai fa parte di me.",
 "Esercizi di riabilitazione", "Per abituarsi prima alla protesi. Stanca e fa un po' male.", "Riabilitazione già completa", "Non durante lo shock", "Il moncone è pronto: serve una protesi per continuare",
 "L'arto deve riposare: ancora %1 h", "Troppa stanchezza per fare esercizio", "Non dentro un veicolo", "Riabilitazione (giorni)", "Giorni con una nuova protesi prima che smetta di essere goffa. Gli esercizi dal pannello della salute accorciano i tempi. 0 = disattivato, le protesi funzionano appieno da subito."],
"KO": ["임시 목발", "임시 목발 만들기", "목발이 부러졌다!", "이 목발은 곧 부러질 것 같다.",
 "재활:", "이 의수족은 아직 어색하다. 익숙해지려면 시간과 운동이 필요하다.", "이제 이 다리로 달릴 수 있다.", "다시 전력 질주할 수 있다.", "이 팔에 점점 익숙해지고 있다.", "의수족이 이제 내 몸 같다.",
 "재활 운동", "의수족에 더 빨리 익숙해집니다. 지구력을 소모하고 조금 아픕니다.", "이미 재활이 끝났습니다", "쇼크 상태에서는 할 수 없습니다", "절단부는 준비됐습니다. 계속하려면 의수족이 필요합니다",
 "팔다리를 쉬게 해야 합니다: %1시간 남음", "너무 지쳐서 운동할 수 없습니다", "차량 안에서는 할 수 없습니다", "재활 (일)", "새 의수족을 착용하고 어색함이 사라질 때까지 걸리는 일수입니다. 건강 창의 재활 운동으로 줄일 수 있습니다. 0 = 끔, 처음부터 완전히 작동합니다."],
"PL": ["Prowizoryczna kula", "Zrób prowizoryczną kulę", "Kula się złamała!", "Ta kula zaraz nie wytrzyma.",
 "Rehabilitacja:", "Ta proteza jest nieporęczna. Potrzebuję czasu i ćwiczeń, żeby się przyzwyczaić.", "Mogę już biegać na tej nodze.", "Znów mogę biec sprintem.", "Zaczynam opanowywać tę rękę.", "Proteza jest już częścią mnie.",
 "Ćwiczenia rehabilitacyjne", "Szybsze przyzwyczajenie do protezy. Męczy i trochę boli.", "Rehabilitacja już zakończona", "Nie podczas wstrząsu", "Kikut jest gotowy: do dalszych ćwiczeń potrzebna jest proteza",
 "Kończyna musi odpocząć: jeszcze %1 godz.", "Zbyt duże zmęczenie na ćwiczenia", "Nie w pojeździe", "Rehabilitacja (dni)", "Liczba dni noszenia nowej protezy, zanim przestanie być nieporęczna. Ćwiczenia z panelu zdrowia skracają ten czas. 0 = wyłączone, protezy od razu działają w pełni."],
"PTBR": ["Muleta Improvisada", "Fazer Muleta Improvisada", "A muleta quebrou!", "Esta muleta está prestes a ceder.",
 "Reabilitação:", "Esta prótese é desajeitada. Preciso de tempo e exercício para me acostumar.", "Já consigo correr com esta perna.", "Já consigo disparar de novo.", "Estou pegando o jeito deste braço.", "A prótese já faz parte de mim.",
 "Exercícios de reabilitação", "Acostume-se mais rápido à prótese. Cansa e dói um pouco.", "Reabilitação já concluída", "Não durante o choque", "O coto está pronto: é preciso uma prótese para continuar",
 "O membro precisa descansar: faltam %1 h", "Cansaço demais para se exercitar", "Não dentro de um veículo", "Reabilitação (dias)", "Dias usando uma prótese nova até ela deixar de ser desajeitada. Os exercícios do painel de saúde encurtam esse tempo. 0 = desativado, as próteses funcionam plenamente desde o início."],
"RU": ["Самодельный костыль", "Сделать самодельный костыль", "Костыль сломался!", "Этот костыль вот-вот сломается.",
 "Реабилитация:", "Протез пока неудобный. Чтобы привыкнуть, нужны время и упражнения.", "Теперь на этой ноге можно бегать.", "Я снова могу бежать изо всех сил.", "Начинаю привыкать к этой руке.", "Протез теперь как часть меня.",
 "Реабилитационные упражнения", "Помогают быстрее привыкнуть к протезу. Утомляют и немного болезненны.", "Реабилитация уже завершена", "Нельзя в состоянии шока", "Культя готова: для продолжения нужен протез",
 "Конечности нужен отдых: ещё %1 ч", "Слишком сильная усталость для упражнений", "Нельзя в транспорте", "Реабилитация (дни)", "Сколько дней нужно носить новый протез, чтобы он перестал быть неудобным. Упражнения из окна здоровья сокращают срок. 0 = выключено, протезы сразу работают в полную силу."],
"TR": ["Derme Çatma Koltuk Değneği", "Derme Çatma Koltuk Değneği Yap", "Koltuk değneği kırıldı!", "Bu koltuk değneği kırılmak üzere.",
 "Rehabilitasyon:", "Bu protez beni sakarlaştırıyor. Alışmak için zamana ve egzersize ihtiyacım var.", "Artık bu bacakla koşabiliyorum.", "Yeniden depar atabiliyorum.", "Bu kola alışmaya başladım.", "Protez artık bir parçam gibi.",
 "Rehabilitasyon egzersizleri", "Proteze daha çabuk alışmanı sağlar. Yorar ve biraz acıtır.", "Rehabilitasyon zaten tamamlandı", "Şoktayken yapılamaz", "Güdük hazır: devam etmek için protez gerekli",
 "Uzvun dinlenmesi gerekiyor: %1 saat kaldı", "Egzersiz için çok yorgunsun", "Araç içinde yapılamaz", "Rehabilitasyon (gün)", "Yeni bir protezin sakarlığı geçene kadar takılması gereken gün sayısı. Sağlık panelindeki egzersizler süreyi kısaltır. 0 = kapalı, protezler baştan itibaren tam çalışır."],
"UA": ["Саморобна милиця", "Зробити саморобну милицю", "Милиця зламалася!", "Ця милиця ось-ось зламається.",
 "Реабілітація:", "Протез поки що незручний. Щоб звикнути, потрібні час і вправи.", "Тепер на цій нозі можна бігати.", "Я знову можу бігти щодуху.", "Починаю звикати до цієї руки.", "Протез тепер ніби частина мене.",
 "Реабілітаційні вправи", "Допомагають швидше звикнути до протеза. Втомлюють і трохи болять.", "Реабілітацію вже завершено", "Не можна у стані шоку", "Кукса готова: щоб продовжити, потрібен протез",
 "Кінцівка має відпочити: ще %1 год", "Надто сильна втома для вправ", "Не можна в транспорті", "Реабілітація (дні)", "Скільки днів треба носити новий протез, щоб він перестав бути незручним. Вправи з вікна здоров'я скорочують цей час. 0 = вимкнено, протези одразу працюють на повну."],
}
for lang, vals in T.items():
    assert len(vals) == len(K), (lang, len(vals)); assert "%1" in vals[15], lang
    byfile = {}
    for (f, k), v in zip(K, vals): byfile.setdefault(f, {})[k] = v
    for f, d in byfile.items():
        p = os.path.join(MEDIA, "lua", "shared", "Translate", lang, f + ".json"); j = json.load(open(p, encoding="utf-8-sig")); j.update(d)
        json.dump(j, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=4)
print("ok", len(T), "idiomas,", len(K), "textos")
