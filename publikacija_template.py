tekst="""Город засыпает — просыпаются фотографы.
Он занят работами по саду весь день, она на работе весь день; лучшее, что приходит на ум — это отложить фотосессии на более свободный период года, держа в уме важность соблюдения режима дня и нормального графика сна и бодрствования. Но как же это скучно... [Читать далее](www.google.com)"""
zagolovok="Бронза пуховика и нежность Павловопосадского платка"
tematika="Фотографирую закутанных Царевн и любуюсь"
data="29.12.2026"
avtor="Феврония"
kommentarii=0
prosmotry=0
likes=0
aktivnost=f"Комментариев: {kommentarii}\n\nПросмотров: {prosmotry}\n\nЛайков: {likes}"
image_url="/static/lazuri.jpg"
maloe_foto=f"![FOTO]({image_url})"
publikacija=[tekst,zagolovok,tematika,avtor,image_url,maloe_foto]
tekst_2="""Немного полразика византийский князь: идеально, когда молитва регулярно на устах, но хотя бы теперь Молитва всегда на плечах. Кто понял, тот понял...[Читать далее](www.google.com)"""
zagolovok_2="Павловопосадский платок и мужчин украшает"
tematika_2="Модные советы и не очень"
data_2="28.12.2026"
avtor_2="Феврония"
image_url_2="/static/zholt.jpg"
maloe_foto_2=f"![FOTO]({image_url_2})"
kommentarii_2=0
prosmotry_2=0
likes_2=0
aktivnost_2=f"Комментариев: {kommentarii_2}\n\nПросмотров: {prosmotry_2}\n\nЛайков: {likes_2}"
zagolovok_3="Тайна сердца и Путевая звезда для друга"
tekst_3="Синий вариант узора павлопосадского платка Тайна сердца реально очень пришелся мне по сердцу, вот почему эта шаль так часто появляется в закутанных фотосессиях...[Читать далее](www.google.com)"""
data_3="27.12.2026"
avtor_3="Феврония"
tematika_3="Фотографирую закутанных Царевн и любуюсь"
image_url_3="/static/bordoviy.jpg"
maloe_foto_3=f"![FOTO]({image_url_3})"
kommentarii_3=0
prosmotry_3=0
likes_3=0
aktivnost_3=f"Комментариев: {kommentarii_3}\n\nПросмотров: {prosmotry_3}\n\n Лайков: {likes_3}"
from datamodels import Publication_Schema
publikacija_eksempjar=Publication_Schema(Дата_публикации = data,
    Автор = avtor,
    Заголовок = zagolovok,
    Тематика= tematika,
    Начало_текста = tekst,
    Малое_фото = maloe_foto,
    Активность_публикации=aktivnost)
publikacija_eksempjar_2=Publication_Schema(Дата_публикации = data_2,
    Автор = avtor_2,
    Заголовок = zagolovok_2,
    Тематика= tematika_2,
    Начало_текста = tekst_2,
    Малое_фото = maloe_foto_2,
Активность_публикации=aktivnost_2)
publikacija_eksempjar_3=Publication_Schema(Дата_публикации = data_3,
    Автор = avtor_3,
    Заголовок = zagolovok_3,
    Тематика= tematika_3,
    Начало_текста = tekst_3,
    Малое_фото = maloe_foto_3,
Активность_публикации=aktivnost_3
)
publikacii_data=[publikacija_eksempjar,publikacija_eksempjar_2,publikacija_eksempjar_3]


