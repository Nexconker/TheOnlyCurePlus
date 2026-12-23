"""Textos de la 3.5.0 (stickers y firmas, carne humana, banco en el menú Construir) en los 11 idiomas. Uso: python add_350_texts.py [carpeta media]"""
import os, sys, json
MEDIA = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"
ST = ["Smiley", "Skull", "Heart", "Star", "Lightning", "Paw", "Flower", "Biohazard", "Bandage", "EightBall"]
K = [("ItemName", "TOC.StickerSheet"), ("ItemName", "TOC.HumanMeat"), ("Recipes", "Make_StickerSheet"), ("Recipes", "Butcher_SeveredLimb"), ("Recipes", "TOC_ProsthesisWorkbench_Build"),
     ("IG_UI", "IGUI_TOC_SignedOwn"), ("IG_UI", "IGUI_TOC_SignText"), ("IG_UI", "IGUI_TOC_SignedOther"), ("IG_UI", "IGUI_TOC_SignedYou"), ("IG_UI", "IGUI_TOC_AteSelf"), ("IG_UI", "IGUI_TOC_AteFirst"), ("IG_UI", "IGUI_TOC_AteHabit"),
     ("ContextMenu", "ContextMenu_TOC_Decor"), ("ContextMenu", "ContextMenu_TOC_Sign"), ("ContextMenu", "ContextMenu_TOC_Sticker")] + [("ContextMenu", "ContextMenu_TOC_Sticker_" + s) for s in ST] + [
     ("ContextMenu", "ContextMenu_TOC_PeelSticker"), ("ContextMenu", "ContextMenu_TOC_WipeSigns"), ("ContextMenu", "ContextMenu_TOC_SignOther"),
     ("Tooltip", "Tooltip_TOC_Signed"), ("Tooltip", "Tooltip_TOC_SignFull"), ("Tooltip", "Tooltip_TOC_NeedPen"), ("Tooltip", "Tooltip_TOC_NeedStickers"), ("Tooltip", "Tooltip_TOC_StickerSheet"), ("Tooltip", "Tooltip_TOC_BuildWorkbench"),
     ("Sandbox", "Sandbox_TOC_Cannibalism"), ("Sandbox", "Sandbox_TOC_Cannibalism_tooltip")]
T = {
"EN": ["Sticker Sheet", "Human Meat", "Make Sticker Sheet", "Butcher Severed Limb", "Prosthesis Workbench",
 "Signed!", "What do you want to write?", "There, signed.", "%1 signed your prosthesis!", "I just ate a part of myself...", "I can't believe I am eating this...", "It is just meat. It doesn't bother me anymore.",
 "Decorate", "Sign it", "Put on a sticker", "Smiley", "Skull", "Heart", "Star", "Lightning bolt", "Paw", "Flower", "Biohazard", "Band-aid", "Eight ball",
 "Peel off the sticker", "Wipe off the signatures", "Sign %1 of %2", "Signatures:", "There is no room for more signatures", "Needs a pen, pencil, marker or crayon", "Needs a sticker sheet", "Right click a prosthesis to put one on it.", "A bench to assemble, take apart and paint prostheses.",
 "Eat severed limbs", "Severed limbs can be cooked, eaten or butchered into human meat. It is hard on the mind at first, and meat from an infected limb can infect whoever eats it, above all if it is raw."],
"ES": ["Plancha de stickers", "Carne humana", "Hacer plancha de stickers", "Despiezar extremidad amputada", "Banco de prótesis",
 "¡Firmada!", "¿Qué quieres escribir?", "Listo, firmada.", "¡%1 firmó tu prótesis!", "Me acabo de comer una parte de mí...", "No puedo creer que esté comiendo esto...", "Es solo carne. Ya no me afecta.",
 "Decorar", "Firmar", "Poner un sticker", "Carita feliz", "Calavera", "Corazón", "Estrella", "Rayo", "Huella", "Flor", "Riesgo biológico", "Curita", "Bola ocho",
 "Quitar el sticker", "Borrar las firmas", "Firmar %1 de %2", "Firmas:", "No caben más firmas", "Hace falta un bolígrafo, lápiz, marcador o crayón", "Hace falta una plancha de stickers", "Haz clic derecho en una prótesis para ponerle uno.", "Un banco para montar, desmontar y pintar prótesis.",
 "Comer extremidades amputadas", "Las extremidades amputadas se pueden cocinar, comer o despiezar en carne humana. Al principio afecta mucho a la mente, y la carne de una extremidad infectada puede infectar a quien la coma, sobre todo cruda."],
"DE": ["Stickerbogen", "Menschenfleisch", "Stickerbogen basteln", "Abgetrennte Gliedmaße zerlegen", "Prothesen-Werkbank",
 "Unterschrieben!", "Was möchtest du schreiben?", "So, unterschrieben.", "%1 hat deine Prothese unterschrieben!", "Ich habe gerade einen Teil von mir selbst gegessen...", "Ich kann nicht glauben, dass ich das esse...", "Es ist nur Fleisch. Es macht mir nichts mehr aus.",
 "Verzieren", "Unterschreiben", "Sticker aufkleben", "Smiley", "Totenkopf", "Herz", "Stern", "Blitz", "Pfote", "Blume", "Biogefahr", "Pflaster", "Billardkugel 8",
 "Sticker abziehen", "Unterschriften abwischen", "%1 von %2 unterschreiben", "Unterschriften:", "Kein Platz für weitere Unterschriften", "Benötigt Kugelschreiber, Bleistift, Filzstift oder Wachsmalstift", "Benötigt einen Stickerbogen", "Rechtsklick auf eine Prothese, um einen Sticker aufzukleben.", "Eine Werkbank zum Zusammenbauen, Zerlegen und Bemalen von Prothesen.",
 "Abgetrennte Gliedmaßen essen", "Abgetrennte Gliedmaßen können gekocht, gegessen oder zu Menschenfleisch zerlegt werden. Anfangs belastet das die Psyche stark, und Fleisch einer infizierten Gliedmaße kann den Esser infizieren, vor allem roh."],
"FR": ["Planche d'autocollants", "Viande humaine", "Fabriquer une planche d'autocollants", "Découper un membre amputé", "Établi de prothèses",
 "Signée !", "Que veux-tu écrire ?", "Voilà, c'est signé.", "%1 a signé ta prothèse !", "Je viens de manger une partie de moi...", "Je n'arrive pas à croire que je mange ça...", "Ce n'est que de la viande. Ça ne me fait plus rien.",
 "Décorer", "Signer", "Coller un autocollant", "Smiley", "Crâne", "Cœur", "Étoile", "Éclair", "Patte", "Fleur", "Risque biologique", "Pansement", "Boule numéro 8",
 "Décoller l'autocollant", "Effacer les signatures", "Signer %1 de %2", "Signatures :", "Il n'y a plus de place pour signer", "Il faut un stylo, un crayon, un marqueur ou un crayon de cire", "Il faut une planche d'autocollants", "Clic droit sur une prothèse pour en coller un.", "Un établi pour assembler, démonter et peindre des prothèses.",
 "Manger les membres amputés", "Les membres amputés peuvent être cuits, mangés ou découpés en viande humaine. C'est dur pour le moral au début, et la viande d'un membre infecté peut infecter celui qui la mange, surtout crue."],
"IT": ["Foglio di adesivi", "Carne umana", "Crea foglio di adesivi", "Macella arto amputato", "Banco per protesi",
 "Firmata!", "Cosa vuoi scrivere?", "Ecco, firmata.", "%1 ha firmato la tua protesi!", "Ho appena mangiato una parte di me...", "Non posso credere di mangiare questa roba...", "È solo carne. Non mi fa più effetto.",
 "Decora", "Firma", "Metti un adesivo", "Faccina", "Teschio", "Cuore", "Stella", "Fulmine", "Zampa", "Fiore", "Rischio biologico", "Cerotto", "Palla otto",
 "Stacca l'adesivo", "Cancella le firme", "Firma %1 di %2", "Firme:", "Non c'è più spazio per altre firme", "Serve una penna, una matita, un pennarello o un pastello", "Serve un foglio di adesivi", "Clic destro su una protesi per attaccarne uno.", "Un banco per montare, smontare e verniciare protesi.",
 "Mangiare arti amputati", "Gli arti amputati si possono cucinare, mangiare o macellare in carne umana. All'inizio pesa molto sulla mente, e la carne di un arto infetto può infettare chi la mangia, soprattutto se cruda."],
"KO": ["스티커 시트", "인육", "스티커 시트 만들기", "절단된 신체 손질하기", "의수족 작업대",
 "서명했다!", "무엇을 쓸까요?", "자, 서명했다.", "%1 님이 당신의 의수족에 서명했습니다!", "방금 내 몸의 일부를 먹었다...", "내가 이걸 먹고 있다니...", "그냥 고기일 뿐이다. 이제 아무렇지도 않다.",
 "꾸미기", "서명하기", "스티커 붙이기", "스마일", "해골", "하트", "별", "번개", "발바닥", "꽃", "생물재해", "반창고", "8번 공",
 "스티커 떼기", "서명 지우기", "%2 님의 %1에 서명하기", "서명:", "더 서명할 자리가 없다", "펜, 연필, 마커 또는 크레용이 필요하다", "스티커 시트가 필요하다", "의수족을 우클릭하면 붙일 수 있다.", "의수족을 조립, 분해하고 칠하는 작업대.",
 "절단된 신체 먹기", "절단된 신체를 요리하거나 먹거나 인육으로 손질할 수 있습니다. 처음에는 정신적으로 힘들며, 감염된 신체의 고기는 특히 날것일 때 먹은 사람을 감염시킬 수 있습니다."],
"PL": ["Arkusz naklejek", "Ludzkie mięso", "Zrób arkusz naklejek", "Rozbierz odciętą kończynę", "Warsztat protetyczny",
 "Podpisane!", "Co chcesz napisać?", "Gotowe, podpisane.", "%1 – nowy podpis na twojej protezie!", "Właśnie jem część siebie...", "Nie wierzę, że to jem...", "To tylko mięso. Już mnie to nie rusza.",
 "Ozdób", "Podpisz", "Naklej naklejkę", "Uśmiech", "Czaszka", "Serce", "Gwiazda", "Błyskawica", "Łapa", "Kwiat", "Zagrożenie biologiczne", "Plaster", "Bila z ósemką",
 "Odklej naklejkę", "Zmaż podpisy", "Podpisz: %1 (%2)", "Podpisy:", "Nie ma miejsca na więcej podpisów", "Potrzebny długopis, ołówek, marker lub kredka", "Potrzebny arkusz naklejek", "Kliknij protezę prawym przyciskiem, aby ją okleić.", "Warsztat do składania, rozbierania i malowania protez.",
 "Jedzenie odciętych kończyn", "Odcięte kończyny można gotować, jeść lub rozbierać na ludzkie mięso. Na początku mocno obciąża to psychikę, a mięso z zakażonej kończyny może zakazić jedzącego, zwłaszcza surowe."],
"PTBR": ["Cartela de Adesivos", "Carne Humana", "Fazer Cartela de Adesivos", "Desossar Membro Amputado", "Bancada de Próteses",
 "Assinada!", "O que você quer escrever?", "Pronto, assinada.", "%1 assinou a sua prótese!", "Acabei de comer uma parte de mim...", "Não acredito que estou comendo isto...", "É só carne. Já não me incomoda.",
 "Decorar", "Assinar", "Colar um adesivo", "Carinha feliz", "Caveira", "Coração", "Estrela", "Raio", "Pata", "Flor", "Risco biológico", "Curativo", "Bola oito",
 "Tirar o adesivo", "Apagar as assinaturas", "Assinar %1 de %2", "Assinaturas:", "Não há espaço para mais assinaturas", "Precisa de caneta, lápis, marcador ou giz de cera", "Precisa de uma cartela de adesivos", "Clique com o botão direito em uma prótese para colar um.", "Uma bancada para montar, desmontar e pintar próteses.",
 "Comer membros amputados", "Membros amputados podem ser cozidos, comidos ou desossados em carne humana. No começo pesa muito na mente, e a carne de um membro infectado pode infectar quem a comer, principalmente crua."],
"RU": ["Лист наклеек", "Человечина", "Сделать лист наклеек", "Разделать ампутированную конечность", "Верстак для протезов",
 "Подписано!", "Что написать?", "Готово, подписано.", "%1: новая подпись на вашем протезе!", "Это была часть меня...", "Не могу поверить, что я это ем...", "Это просто мясо. Меня это больше не трогает.",
 "Украсить", "Подписать", "Наклеить наклейку", "Смайлик", "Череп", "Сердце", "Звезда", "Молния", "Лапа", "Цветок", "Биологическая опасность", "Пластырь", "Шар-восьмёрка",
 "Снять наклейку", "Стереть подписи", "Подписать: %1 (%2)", "Подписи:", "Для новых подписей нет места", "Нужна ручка, карандаш, маркер или мелок", "Нужен лист наклеек", "Щёлкните правой кнопкой по протезу, чтобы наклеить.", "Верстак для сборки, разборки и покраски протезов.",
 "Есть ампутированные конечности", "Ампутированные конечности можно готовить, есть или разделывать на человечину. Поначалу это сильно бьёт по психике, а мясо заражённой конечности может заразить того, кто его съест, особенно сырое."],
"TR": ["Çıkartma Sayfası", "İnsan Eti", "Çıkartma Sayfası Yap", "Kesilmiş Uzvu Parçala", "Protez Tezgahı",
 "İmzalandı!", "Ne yazmak istiyorsun?", "Tamam, imzalandı.", "%1 protezini imzaladı!", "Az önce kendimden bir parça yedim...", "Bunu yediğime inanamıyorum...", "Sadece et. Artık beni rahatsız etmiyor.",
 "Süsle", "İmzala", "Çıkartma yapıştır", "Gülen yüz", "Kuru kafa", "Kalp", "Yıldız", "Şimşek", "Pati", "Çiçek", "Biyolojik tehlike", "Yara bandı", "Sekiz numaralı top",
 "Çıkartmayı sök", "İmzaları sil", "İmzala: %1 (%2)", "İmzalar:", "Daha fazla imza için yer yok", "Tükenmez kalem, kurşun kalem, keçeli kalem veya mum boya gerekli", "Çıkartma sayfası gerekli", "Yapıştırmak için proteze sağ tıkla.", "Protez montajı, sökümü ve boyaması için bir tezgah.",
 "Kesilmiş uzuvları yeme", "Kesilmiş uzuvlar pişirilebilir, yenebilir veya insan etine parçalanabilir. Başta akıl sağlığını zorlar ve enfekte bir uzvun eti, özellikle çiğse, yiyen kişiyi enfekte edebilir."],
"UA": ["Аркуш наліпок", "Людське м'ясо", "Зробити аркуш наліпок", "Розібрати ампутовану кінцівку", "Верстак для протезів",
 "Підписано!", "Що написати?", "Готово, підписано.", "%1: новий підпис на вашому протезі!", "Це була частина мене...", "Не можу повірити, що я це їм...", "Це просто м'ясо. Мене це більше не чіпає.",
 "Прикрасити", "Підписати", "Наклеїти наліпку", "Смайлик", "Череп", "Серце", "Зірка", "Блискавка", "Лапа", "Квітка", "Біологічна небезпека", "Пластир", "Куля-вісімка",
 "Зняти наліпку", "Стерти підписи", "Підписати: %1 (%2)", "Підписи:", "Для нових підписів немає місця", "Потрібна ручка, олівець, маркер або крейда", "Потрібен аркуш наліпок", "Клацніть правою кнопкою по протезу, щоб наклеїти.", "Верстак для складання, розбирання та фарбування протезів.",
 "Їсти ампутовані кінцівки", "Ампутовані кінцівки можна готувати, їсти або розбирати на людське м'ясо. Спочатку це сильно б'є по психіці, а м'ясо зараженої кінцівки може заразити того, хто його з'їсть, особливо сире."],
}
assert len(T) == 11
for lang, vals in T.items():
    assert len(vals) == len(K), (lang, len(vals), len(K)); d0 = {k: v for (_, k), v in zip(K, vals)}
    assert "%1" in d0["IGUI_TOC_SignedYou"] and "%1" in d0["ContextMenu_TOC_SignOther"] and "%2" in d0["ContextMenu_TOC_SignOther"], lang
    byfile = {}
    for (f, k), v in zip(K, vals): byfile.setdefault(f, {})[k] = v
    for f, d in byfile.items():
        p = os.path.join(MEDIA, "lua", "shared", "Translate", lang, f + ".json"); j = json.load(open(p, encoding="utf-8-sig")); j.update(d)
        json.dump(j, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=4)
print("ok", len(T), "idiomas,", len(K), "textos")
