import asyncio
from io import BytesIO
from urllib import request
import datetime
from urllib.parse import uses_netloc

import pandas as pd
from colorama import *
from fastapi import FastAPI, UploadFile, File
from fastapi import HTTPException
from fastapi import Depends
from fastapi import Request
from typing import Annotated
import uvicorn
from pydantic import BaseModel, Field, ValidationError
from dotenv import find_dotenv, load_dotenv
import os
from tokenize import String

from websockets.legacy.server import HTTPResponse

load_dotenv(find_dotenv())
#заяц включен
from faststream.rabbit.fastapi import RabbitBroker, RabbitRouter
broker = RabbitBroker(url=os.getenv("CLOUDAMQP_URL"))
router=RabbitRouter(url=os.getenv("CLOUDAMQP_URL"))
app = FastAPI()
from frontend import gamajun
app.mount("/gamajun",gamajun)
#работа с базой данных
from sqlalchemy import  DateTime, String, Float, Column, Integer, func,Text, BIGINT
from sqlalchemy import  select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from psycopg2.errors import *
engine = create_async_engine(os.getenv("DBURL"),echo=True,max_overflow=5,pool_size=5)
session_factory = async_sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False)
from datamodels import Base,Otzyvy,Platoky,Symboly,Banda,Posechenije,Users, Publikacija,Seanss
from datamodels import Platok_Schema,Symbol_Schema,Banda_Schema,User_To_Action,Publikacija_Schema
@app.get("/ban", summary="root",tags=["DEBUG"])
def user_to_ban(user_to_ban: Annotated[User_To_Action,Depends()]):
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    # создание интерфейса для sql запроса
    cursor = connection.cursor()
    zapros = "UPDATE Пользователи SET Разрешение=0 WHERE Никнейм=%s"
    # отправить запрос системе управления
    cursor.execute(zapros, (user_to_ban.Имя_Пользователя,))
    connection.commit()
    cursor.close()
    connection.close()
    soobzhenije=(f"{user_to_ban}"+ "забанен")
    return soobzhenije
@app.get("/pomilovat", summary="root",tags=["DEBUG"])
def user_to_ban(user_to_pomilovat: Annotated[User_To_Action,Depends()]):
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    # создание интерфейса для sql запроса
    cursor = connection.cursor()
    zapros = "UPDATE Пользователи SET Разрешение='Активен' WHERE Никнейм=%s"
    # отправить запрос системе управления
    cursor.execute(zapros, (user_to_pomilovat.Имя_Пользователя,))
    connection.commit()
    cursor.close()
    connection.close()
    soobzhenije=(f"{user_to_pomilovat}"+ "разблокирован")
    return soobzhenije
#@app.post("/symboly", summary="Platok", tags=["Symboli"])
@router.post("/symboly", summary="Platok",tags=["Symboli"])
async def create_tradicii(symbol: Annotated[Symbol_Schema, Depends()]):
    try:
        symbol_eksemp = Symboly(id=symbol.id,Название_Символа=symbol.Название_Символа,
            Значение_Символа=symbol.Значение_Символа,
            Встречается_На_Платках=symbol.Встречается_На_Платках,
            Ассоциативная_Иллюстрация_1=symbol.Ассоциативная_Иллюстрация_1,
            Ассоциативная_Иллюстрация_2=symbol.Ассоциативная_Иллюстрация_2,
            Символ_На_Платке_1=symbol.Символ_На_Платке_1, Символ_На_Платке_2=symbol.Символ_На_Платке_2,
            Символ_На_Платке_3=symbol.Символ_На_Платке_3, Символ_На_Платке_4=symbol.Символ_На_Платке_4,
            Символ_На_Платке_5=symbol.Символ_На_Платке_5)
        session = session_factory()
        session.add(symbol_eksemp)
        await session.commit()
        await session.close()
        #заяц_включён
        try:
            await router.broker.publish(message=f"{symbol}", queue="PLATOKY")
            return symbol
        except:
            raise HTTPException(status_code=500, detail="Проблема с брокером")
    except:
        raise HTTPException(status_code=500, detail="Проблема с базой данных")

@app.get("/root", summary="root",tags=["DEBUG"])
def root():
    return {"message": "Здарова, начальник!!!"}
from raw_html import autorize_page, wrong_password, adminka_main
from fastapi.responses import HTMLResponse
from starlette.responses import HTMLResponse as htmlresponse
from fastapi.responses import RedirectResponse
from fastapi import Response
from fastapi import Form
from fastapi import Query
from fastapi import Request
from fastapi.templating import Jinja2Templates
app = FastAPI()
templates = Jinja2Templates(directory="templates")
import bcrypt
import uuid
@app.post("/adminkamain", summary="admin",tags=["admin"],response_class=htmlresponse)
async def adminka_main(request: Request,username: Annotated[str,Query()],x_custom_header: Annotated[str,Query()]):
    print(username,x_custom_header)
    return templates.TemplateResponse(request=request,name="adminka_main.html")
@app.get("/admin", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def admin_panel_vhod():
    return autorize_page
@app.post("/wrong_password", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def admin_panel_vhod():
    return wrong_password
@app.post("/authorize", summary="admin",tags=["admin"])
async def authorization(Username: str = Form(),Password: str = Form()):
    session = session_factory()
    async with (session):
        query0 = select(Users).where(Users.Никнейм == Username)
        result0 = await session.execute(query0)
        polzovatel_DB = result0.scalars().first()
        if polzovatel_DB is None:
            return RedirectResponse(url="/wrong_password")
        else:
            query00 = select(Users.ОтпечатокПароля).where(Users.Никнейм == Username)
            result00 = await session.execute(query00)
            password_DB = result00.scalars().all()[0]
            hash_etal = password_DB.encode("utf-8")
            password_bytes = Password.encode("utf-8")
            is_correct = bcrypt.checkpw(password_bytes, hash_etal)
            if is_correct:
                query000 = select(Users.Разрешение).where(Users.Никнейм == Username)
                result000 = await session.execute(query000)
                user_status = result000.scalars().all()[0]
                if user_status == "Активен":
                    x_custom_header=uuid.uuid4()
                    workseanss=Seanss(Имя_Пользователя=Username,Сессия=str(x_custom_header))
                    session.add(workseanss)
                    await session.commit()
                    await session.close()
                    return RedirectResponse(url=f"/adminkamain/?username={Username}&x_custom_header={x_custom_header}")
            else:
                await session.close()
                return RedirectResponse(url="/wrong_password")
#ВВОД СТАРОГО ОБРАЗЦА С PYDANTIC БЕЗ ЗАВИСИМОСТЕЙ
#@app.post("/platoky_dict2", summary="Platok",tags=["Platok"])
#async def create_platok_dict(id: int,avtor_platka: str,nazvanije_platka: str,kolorit_1: str,kolorit_2: str,kolorit_3: str,
#kolorit_4: str, kolorit_5: str, uzor_temeni: str, uzor_serdceviny: str, uzor_storon: str,uzor_uglov: str,
#uzor_kraja: str, cvety_ornament: str, izobrazheniy_cvetok_1: str, izobrazheniy_cvetok_2: str, izobrazheniy_cvetok_3: str,
#izobrazheniy_cvetok_4: str, izobrazheniy_cvetok_5: str, razmer_platka: str, material_platka: str, material_bahromi: str):
#peremycka="; ;"
#soobshenije0=[]
#platok_s_api_data = {}
#platok_s_api_data["id"] = id
#soobshenije1 =  soobshenije0 + id
#platok_s_api_data["avtor_platka"] = avtor_platka
#soobshenije2 = soobshenije1 + peremycka + avtor_platka
#platok_s_api_data["nazvanije_platka"] = nazvanije_platka
#soobshenije3 = soobshenije2 + peremycka + nazvanije_platka
#platok_s_api_data["kolorit_1"] = kolorit_1
#soobshenije4 = soobshenije3 + peremycka + kolorit_1
#platok_s_api_data["kolorit_2"] = kolorit_2
#soobshenije5 = soobshenije4 + peremycka + kolorit_2
#platok_s_api_data["kolorit_3"] = kolorit_3
#soobshenije6= soobshenije5 + peremycka + kolorit_3
#platok_s_api_data["kolorit_4"] = kolorit_4
#soobshenije7 = soobshenije6 + peremycka + kolorit_4
#platok_s_api_data["kolorit_5"] = kolorit_5
#soobshenije8 = soobshenije7 + peremycka + kolorit_5
#platok_s_api_data["uzor_temeni"] = uzor_temeni
#soobhsenije9 = soobshenije8 + peremycka + uzor_temeni
#platok_s_api_data["uzor_serdceviny"] = uzor_serdceviny
#soobhsenije10=soobhsenije9 + peremycka + uzor_serdceviny
#platok_s_api_data["uzor_storon"] = uzor_storon
#soobhsenije11=soobhsenije10 + peremycka + uzor_storon
#platok_s_api_data["uzor_uglov"] = uzor_uglov
#soobshenije12=soobhsenije11 + peremycka + uzor_uglov
#platok_s_api_data["uzor_kraja"] = uzor_kraja
#soobshenije13=soobshenije12 + peremycka + uzor_kraja
#platok_s_api_data["cvety_ornament"] = cvety_ornament
#soobshenije14=soobshenije13+peremycka + cvety_ornament
#platok_s_api_data["izobrazheniy_cvetok_1"] = izobrazheniy_cvetok_1
#soobshenije15=soobshenije14 + peremycka + izobrazheniy_cvetok_1
#platok_s_api_data["izobrazheniy_cvetok_2"] = izobrazheniy_cvetok_2
#soobshenije16 = soobshenije15 + peremycka + izobrazheniy_cvetok_2
#platok_s_api_data["izobrazheniy_cvetok_3"] = izobrazheniy_cvetok_3
#soobshenije17 = soobshenije16 + peremycka + izobrazheniy_cvetok_3
#platok_s_api_data["izobrazheniy_cvetok_4"] = izobrazheniy_cvetok_4
#soobshenije18 = soobshenije17 + peremycka + izobrazheniy_cvetok_4
#platok_s_api_data["izobrazheniy_cvetok_5"] = izobrazheniy_cvetok_5
#soobshenije19 = soobshenije18 + peremycka + izobrazheniy_cvetok_5
#platok_s_api_data["razmer_platka"] = razmer_platka
#soobshenije20= soobshenije19 + peremycka + razmer_platka
#platok_s_api_data["material_platka"] = material_platka
#soobshenije21=soobshenije20 + peremycka + material_platka
#platok_s_api_data["material_bahromi"] = material_bahromi
#soobshenije22=soobshenije21 + peremycka + material_bahromi
#try:
#platok_kontroll = Platok_Schema(**platok_s_api_data)
#except:
#raise HTTPException(status_code=422, detail="Данные не прошли валидацию")
#try:
#platoch_eksemp = Platoky(id=platok_kontroll.id,Название=platok_kontroll.nazvanije_platka,
#Автор=platok_kontroll.avtor_platka, Колорит_1=platok_kontroll.kolorit_1, Колорит_2=platok_kontroll.kolorit_2,
#Колорит_3=platok_kontroll.kolorit_3, Колорит_4=platok_kontroll.kolorit_4, Колорит_5=platok_kontroll.kolorit_5,
#Узор_темени=platok_kontroll.uzor_temeni,
#Узор_сердцевины=platok_kontroll.uzor_serdceviny,
#Узор_сторон=platok_kontroll.uzor_storon, Узор_углов=platok_kontroll.uzor_uglov,
#Узор_края=platok_kontroll.uzor_kraja,
#Цветы_Орнамент=platok_kontroll.cvety_ornament,
#Изображенный_Цветок_1=platok_kontroll.izobrazheniy_cvetok_1,
#Изображенный_Цветок_2=platok_kontroll.izobrazheniy_cvetok_2,
#Изображенный_Цветок_3=platok_kontroll.izobrazheniy_cvetok_3,
#Изображенный_Цветок_4=platok_kontroll.izobrazheniy_cvetok_4,
#Изображенный_Цветок_5=platok_kontroll.izobrazheniy_cvetok_5,
#Размер_Платка=platok_kontroll.razmer_platka,
#Материал_Платка=platok_kontroll.material_platka,
#session.add(platoch_eksemp)
#await session.commit()
#except:
#raise HTTPException(status_code=500, detail="Проблема с базой данных")
#КРОЛИК ВЫКЛЮЧЕН
#try:
#await router.broker.publish(message=f"{platok_kontroll.nazvanije_platka}{"; ;"}{platok_kontroll.avtor_platka}{"; ;"}{platok_kontroll.kolorit_1}{"; ;"}{platok_kontroll.kolorit_2}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.avtor_platka}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.kolorit_1}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.kolorit_2}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.kolorit_3}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.kolorit_4}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.kolorit_5}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.uzor_temeni}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.uzor_serdceviny}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.uzor_storon}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.uzor_kraja}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.uzor_uglov}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.cvety_ornament}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.izobrazheniy_cvetok_1}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.izobrazheniy_cvetok_2}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.izobrazheniy_cvetok_3}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.izobrazheniy_cvetok_4}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.izobrazheniy_cvetok_5}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.razmer_platka}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.material_platka}", queue="PLATOKY")
#await router.broker.publish(message=f"{platok_kontroll.material_bahromi}", queue="PLATOKY")
#return {"message": "OK"}
#except:
#raise HTTPException(status_code=500, detail="Проблема с брокером")
#ПОЛУЧЕНИЕ ДАННЫХ ПО ПЛАТКУ
@app.get("/platok3", summary="Platok",tags=["Platok"])
async def root(Название_платка: str):
    platok_s_db_data = {}
    query1 = select(Platoky.Автор).where(Platoky.Название == Название_платка)
    session = session_factory()
    result1 = await session.execute(query1)
    avtor = result1.scalars().all()
    platok_s_db_data["Автор"] = avtor
    query2=select(Platoky.Колорит_1).where(Platoky.Название==Название_платка)
    session=session_factory()
    result2 =await session.execute(query2)
    kolorit_1=result2.scalars().all()
    platok_s_db_data["Колорит_1"] = kolorit_1
    query3=select(Platoky.Колорит_2).where(Platoky.Название==Название_платка)
    result3 = await session.execute(query3)
    kolorit_2 = result3.scalars().all()
    platok_s_db_data["Колорит_2"] = kolorit_2
    query4 = select(Platoky.Колорит_3).where(Platoky.Название == Название_платка)
    result4 = await session.execute(query4)
    kolorit_3 = result4.scalars().all()
    platok_s_db_data["Колорит_3"] = kolorit_3
    query5 = select(Platoky.Колорит_4).where(Platoky.Название == Название_платка)
    result5 = await session.execute(query5)
    kolorit_4 = result5.scalars().all()
    platok_s_db_data["Колорит_4"] = kolorit_4
    query6 = select(Platoky.Колорит_5).where(Platoky.Название == Название_платка)
    result6 = await session.execute(query6)
    kolorit_5 = result6.scalars().all()
    platok_s_db_data["Колорит_5"] = kolorit_5
    query7 = select(Platoky.Узор_темени).where(Platoky.Название == Название_платка)
    result7 = await session.execute(query7)
    uzor_temeni = result7.scalars().all()
    platok_s_db_data["Узор_Темени"] = uzor_temeni
    query8 = select(Platoky.Узор_сердцевины).where(Platoky.Название == Название_платка)
    result8 = await session.execute(query8)
    uzor_cerdcevini = result8.scalars().all()
    platok_s_db_data["Узор_Сердцевины"] = uzor_cerdcevini
    query9 = select(Platoky.Узор_края).where(Platoky.Название == Название_платка)
    result9 = await session.execute(query9)
    uzor_krajev = result9.scalars().all()
    platok_s_db_data["Узор_Края"] = uzor_krajev
    query10 = select(Platoky.Узор_сторон).where(Platoky.Название == Название_платка)
    result10 = await session.execute(query10)
    uzor_stroron = result10.scalars().all()
    platok_s_db_data["Узор_Сторон"] = uzor_stroron
    query11 = select(Platoky.Узор_углов).where(Platoky.Название == Название_платка)
    result11 = await session.execute(query11)
    uzor_uglov = result11.scalars().all()
    platok_s_db_data["Узор_Углов"] = uzor_uglov
    query12 = select(Platoky.Цветы_Орнамент).where(Platoky.Название == Название_платка)
    result12 = await session.execute(query12)
    cvety_ornament = result12.scalars().all()
    platok_s_db_data["Соотношение_цветов и орнамента"] =cvety_ornament
    query13 = select(Platoky.Изображенный_Цветок_1).where(Platoky.Название == Название_платка)
    result13 = await session.execute(query13)
    izobr_cvetok_1 = result13.scalars().all()
    platok_s_db_data["Изображенный цветок_1"] = izobr_cvetok_1
    query14 = select(Platoky.Изображенный_Цветок_2).where(Platoky.Название == Название_платка)
    result14 = await session.execute(query14)
    izobr_cvetok_2 = result14.scalars().all()
    platok_s_db_data["Изображенный цветок_2"] = izobr_cvetok_2
    query15 = select(Platoky.Изображенный_Цветок_3).where(Platoky.Название == Название_платка)
    result15 = await session.execute(query15)
    izobr_cvetok_3 = result15.scalars().all()
    platok_s_db_data["Изображенный цветок_3"] = izobr_cvetok_3
    query16 = select(Platoky.Изображенный_Цветок_4).where(Platoky.Название == Название_платка)
    result16 = await session.execute(query16)
    izobr_cvetok_4 = result16.scalars().all()
    platok_s_db_data["Изображенный цветок_4"] = izobr_cvetok_4
    query17 = select(Platoky.Изображенный_Цветок_5).where(Platoky.Название == Название_платка)
    result17 = await session.execute(query17)
    izobr_cvetok_5 = result17.scalars().all()
    platok_s_db_data["Изображенный цветок_5"] = izobr_cvetok_5
    query18 = select(Platoky.Размер_Платка).where(Platoky.Название == Название_платка)
    result18 = await session.execute(query18)
    razmer_platka = result18.scalars().all()
    platok_s_db_data["Размер_Платка"] = razmer_platka
    query19 = select(Platoky.Материал_Платка).where(Platoky.Название == Название_платка)
    result19 = await session.execute(query19 )
    material_platka = result19.scalars().all()
    platok_s_db_data["Материал_Платка"] = material_platka
    query20 = select(Platoky.Материал_Бахромы).where(Platoky.Название == Название_платка)
    result20 = await session.execute(query20)
    material_bahromi = result20.scalars().all()
    platok_s_db_data["Материал_Бахромы"] = material_bahromi
    return platok_s_db_data
#ВВОД СТАРОГО ОБРАЗЦА БЕЗ КОНТРАКТА С PYDANTIC И БЕЗ ЗАВИСИМОСТЕЙ
#@app.post("/platoky_dict", summary="Platok",tags=["Platok"])
#async def create_platok_dict2(id: int,avtor_platka: str,nazvanije_platka: str,kolorit_1: str,kolorit_2: str,kolorit_3: str,
#kolorit_4: str, kolorit_5: str, uzor_temeni: str, uzor_serdceviny: str, uzor_storon: str,uzor_uglov: str,
#uzor_kraja: str, cvety_ornament: str, izobrazheniy_cvetok_1: str, izobrazheniy_cvetok_2: str, izobrazheniy_cvetok_3: str,
#izobrazheniy_cvetok_4: str, izobrazheniy_cvetok_5: str, razmer_platka: str, material_platka: str, material_bahromi: str):
#peremycka = "; ;"
#platok_s_api_data = {}
#platok_s_api_data["id"] = id
#soobshenije1 = str(id)
#platok_s_api_data["avtor_platka"] = avtor_platka
#soobshenije2 = soobshenije1 + peremycka + avtor_platka
#platok_s_api_data["nazvanije_platka"] = nazvanije_platka
#soobshenije3 = soobshenije2 + peremycka + nazvanije_platka
#platok_s_api_data["kolorit_1"] = kolorit_1
#soobshenije4 = soobshenije3 + peremycka + kolorit_1
#platok_s_api_data["kolorit_2"] = kolorit_2
#soobshenije5 = soobshenije4 + peremycka + kolorit_2
#platok_s_api_data["kolorit_3"] = kolorit_3
#soobshenije6 = soobshenije5 + peremycka + kolorit_3
#platok_s_api_data["kolorit_4"] = kolorit_4
#soobshenije7 = soobshenije6 + peremycka + kolorit_4
#platok_s_api_data["kolorit_5"] = kolorit_5
#soobshenije8 = soobshenije7 + peremycka + kolorit_5
#platok_s_api_data["uzor_temeni"] = uzor_temeni
#soobhsenije9 = soobshenije8 + peremycka + uzor_temeni
#platok_s_api_data["uzor_serdceviny"] = uzor_serdceviny
#soobhsenije10 = soobhsenije9 + peremycka + uzor_serdceviny
#platok_s_api_data["uzor_storon"] = uzor_storon
#soobhsenije11 = soobhsenije10 + peremycka + uzor_storon
#platok_s_api_data["uzor_uglov"] = uzor_uglov
#soobshenije12 = soobhsenije11 + peremycka + uzor_uglov
#platok_s_api_data["uzor_kraja"] = uzor_kraja
#soobshenije13 = soobshenije12 + peremycka + uzor_kraja
#platok_s_api_data["cvety_ornament"] = cvety_ornament
#soobshenije14 = soobshenije13 + peremycka + cvety_ornament
#platok_s_api_data["izobrazheniy_cvetok_1"] = izobrazheniy_cvetok_1
#soobshenije15 = soobshenije14 + peremycka + izobrazheniy_cvetok_1
#platok_s_api_data["izobrazheniy_cvetok_2"] = izobrazheniy_cvetok_2
#soobshenije16 = soobshenije15 + peremycka + izobrazheniy_cvetok_2
#platok_s_api_data["izobrazheniy_cvetok_3"] = izobrazheniy_cvetok_3
#soobshenije17 = soobshenije16 + peremycka + izobrazheniy_cvetok_3
#platok_s_api_data["izobrazheniy_cvetok_4"] = izobrazheniy_cvetok_4
#soobshenije18 = soobshenije17 + peremycka + izobrazheniy_cvetok_4
#platok_s_api_data["izobrazheniy_cvetok_5"] = izobrazheniy_cvetok_5
#soobshenije19 = soobshenije18 + peremycka + izobrazheniy_cvetok_5
#platok_s_api_data["razmer_platka"] = razmer_platka
#soobshenije20 = soobshenije19 + peremycka + razmer_platka
#platok_s_api_data["material_platka"] = material_platka
#soobshenije21 = soobshenije20 + peremycka + material_platka
#platok_s_api_data["material_bahromi"] = material_bahromi
#soobshenije22 = soobshenije21 + peremycka + material_bahromi
#try:
#platok_kontroll = Platok_Schema(**platok_s_api_data)
#except:
#raise HTTPException(status_code=422, detail="Данные не прошли валидацию")
#ЗАЯЦ ВЫКЛЮЧЕН
#try:
#await router.broker.publish(message=f"{soobshenije22}", queue="PLATOKY")
#return {"платок в публикацию": platok_kontroll}
#except:
#raise HTTPException(status_code=500, detail="Проблема с брокером")
#ВВОД ДАННЫХ ПЛАТКА
#@app.post("/platoky_vvod", summary="Platok",tags=["Platok"]
#кролмк включен
@router.post("/publikacija_vvod", summary="Publikacija",tags=["Publikacija"])
async def insert_publikacija(publikacija: Annotated[Publikacija_Schema,Depends()]):
    session=session_factory()
    publikacija_eksemp=Publikacija(Заголовок=publikacija.Заголовок,Тематика=publikacija.Тематика,Текст=publikacija.Текст)
    session.add(publikacija_eksemp)
    await session.commit()
    await session.close()
    return publikacija
@router.post("/platoky_vvod", summary="Platok",tags=["Platok"])
async def insert_platky(platok: Annotated[Platok_Schema,Depends()]):
    session=session_factory()
    query=select(Platoky).where(Platoky.Название==platok.Название_Платка)
    result=await session.execute(query)
    unikalnost_platka=result.scalar_one_or_none()
    if unikalnost_platka is None:
        session = session_factory()
        query2 = select(Platoky).where(Platoky.id == platok.id)
        result2 = await session.execute(query2)
        unikalnost_id = result2.scalar_one_or_none()
        if unikalnost_id is None:
            try:
                platoch_eksemp = Platoky(id=platok.id, Название=platok.Название_Платка,
                                         Автор=platok.Автор_Платка, Колорит_1=platok.Колорит_1,
                                         Колорит_2=platok.Колорит_2, Колорит_3=platok.Колорит_3,
                                         Колорит_4=platok.Колорит_4, Колорит_5=platok.Колорит_5,
                                         Узор_темени=platok.Узор_Темени,
                                         Узор_сердцевины=platok.Узор_Сердцевины, Узор_сторон=platok.Узор_Сторон,
                                         Узор_углов=platok.Узор_Углов,
                                         Узор_края=platok.Узор_Края, Цветы_Орнамент=platok.Цветы_Орнамент,
                                         Изображенный_Цветок_1=platok.Изображённый_Цветок_1,
                                         Изображенный_Цветок_2=platok.Изображённый_Цветок_2,
                                         Изображенный_Цветок_3=platok.Изображённый_Цветок_3,
                                         Изображенный_Цветок_4=platok.Изображённый_Цветок_4,
                                         Изображенный_Цветок_5=platok.Изображённый_Цветок_5,
                                         Размер_Платка=platok.Размер_Платка, Материал_Платка=platok.Материал_Платка,
                                         Материал_Бахромы=platok.Материал_Бахромы)
                session = session_factory()
                session.add(platoch_eksemp)
                await session.commit()
                await session.close()
                try:
                    await router.broker.publish(message="Добавлен новый платок", queue="PLATOKY")
                    await router.broker.publish(message=f"{platok}", queue="PLATOKY")
                    return platok
                except: raise HTTPException(status_code=500, detail="Проблема с брокером")
            except: raise HTTPException(status_code=500, detail="Проблема с базой данных")
        else: raise HTTPException(status_code=428, detail="ID занят")
    else: raise HTTPException(status_code=428, detail="Такой платок уже есть")
#@app.post("/platoky_vvod", summary="Platok",tags=["Platok"]
#кролмк включен
@router.post("/platoky_grupovoy", summary="Platok",tags=["Platok"])
async def insert_boundle_platoky(file:UploadFile = File(...)):
    #проверка расширения файла
    if not (file.filename.endswith(".xls") or file.filename.endswith(".xlsx") or file.filename.endswith(".csv")):
        raise HTTPException(status_code=400, detail="В обработку принмаем только EXCEL, дятел!!! ")
    try:
        contents = await file.read()
        dataframe=pd.read_excel(BytesIO(contents))
        nazvanije_platki_vstavka=dataframe.iloc[:,1].tolist()
        id_platki_vstavka=dataframe.iloc[:,0].tolist()
    except: raise HTTPException(status_code=428, detail="Не удалось обработать входящий файл")
    try:
        session=session_factory()
        query11 = select(Platoky.Название)
        result11 = await session.execute(query11)
        nazvanije_platki_DB=result11.scalars().all()
        query22 = select(Platoky.id)
        result22 = await session.execute(query22)
        id_platki_DB = result22.scalars().all()
        await session.close()
    except: raise HTTPException(status_code=500, detail="Проблема с БД при предварительной проверке данных")
    zanjatyje_id=[]
    zanjatyje_imena=[]
    for i in range(len(nazvanije_platki_vstavka)):
        if nazvanije_platki_vstavka[i] in nazvanije_platki_DB:
            zanjatyje_imena.append(nazvanije_platki_vstavka[i])
        if id_platki_vstavka[i] in id_platki_DB:
            zanjatyje_id.append(str(id_platki_vstavka[i]))
    if len(zanjatyje_imena) > 0 or len(zanjatyje_id)>0:
        soobhenije2 = ("Эти названия платков уже есть в БД")
        soobhenije1 = ("Эти артикулы платков уже заняты в БД")
        return soobhenije2, zanjatyje_imena, soobhenije1, zanjatyje_id
    platok_vstavka = []
    bityje_rjady = []
    platok_predstav = ["id: ", "Название платка: ", "Автор платка: ", "Вариант окраски 1: ",
    "Вариант окраски 2: ", "Вариант окраски 3 ", "Вариант окраски 4: ", "Вариант окраски 5: ",
    "Узор темени: ", "Узор сердцевины: ", "Узор сторон: ", "Узор углов: ", "Узор края: ",
    "Соотношение цветов и узора: ", "Нарисованный цветок 1: ", "Нарисованный цветок 2: ",
    "Нарисованный цветок 3: ", "Нарисованный цветок 4: ", "Нарисованный цветок 5: ",
    "Размер платка: ", "Материал платка: ", "Материал бахромы: "]
    for i in range(len(nazvanije_platki_vstavka)):
        platok_s_excel_data = {}
        platok_s_excel_data["id"] = dataframe.iloc[i,0]
        platok_s_excel_data["Название_Платка"] = dataframe.iloc[i, 1]
        platok_s_excel_data["Автор_Платка"]= dataframe.iloc[i, 2]
        platok_s_excel_data["Колорит_1"] = dataframe.iloc[i, 3]
        platok_s_excel_data["Колорит_2"] = dataframe.iloc[i, 4]
        platok_s_excel_data["Колорит_3"] = dataframe.iloc[i, 5]
        platok_s_excel_data["Колорит_4"] = dataframe.iloc[i, 6]
        platok_s_excel_data["Колорит_5"] = dataframe.iloc[i, 7]
        platok_s_excel_data["Узор_Темени"] = dataframe.iloc[i, 8]
        platok_s_excel_data["Узор_Сердцевины"] = dataframe.iloc[i, 9]
        platok_s_excel_data["Узор_Сторон"] = dataframe.iloc[i, 10]
        platok_s_excel_data["Узор_Углов"] = dataframe.iloc[i, 11]
        platok_s_excel_data["Узор_Края"] = dataframe.iloc[i, 12]
        platok_s_excel_data["Цветы_Орнамент"] = dataframe.iloc[i, 13]
        platok_s_excel_data["Изображённый_Цветок_1"] = dataframe.iloc[i, 14]
        platok_s_excel_data["Изображённый_Цветок_2"] = dataframe.iloc[i, 15]
        platok_s_excel_data["Изображённый_Цветок_3"] = dataframe.iloc[i, 16]
        platok_s_excel_data["Изображённый_Цветок_4"] = dataframe.iloc[i, 17]
        platok_s_excel_data["Изображённый_Цветок_5"] = dataframe.iloc[i, 18]
        platok_s_excel_data["Размер_Платка"] = dataframe.iloc[i, 19]
        platok_s_excel_data["Материал_Платка"] = dataframe.iloc[i, 20]
        platok_s_excel_data["Материал_Бахромы"] = dataframe.iloc[i, 21]
        try:
            platok_kontroll = Platok_Schema(**platok_s_excel_data)
        except:
            soobjenije3=("Платок под данным id не прошёл валидацию->>>")
            peremycka=(" ")
            bityje_rjady.append(soobjenije3+peremycka+str(dataframe.iloc[i,0]))
            continue
        try:
            session = session_factory()
            platoch_eksemp = Platoky(id=platok_kontroll.id,Название=platok_kontroll.Название_Платка,
            Автор=platok_kontroll.Автор_Платка, Колорит_1=platok_kontroll.Колорит_1,
            Колорит_2=platok_kontroll.Колорит_2, Колорит_3=platok_kontroll.Колорит_3,
            Колорит_4=platok_kontroll.Колорит_4, Колорит_5=platok_kontroll.Колорит_5,
            Узор_темени=platok_kontroll.Узор_Темени, Узор_сердцевины=platok_kontroll.Узор_Сердцевины,
            Узор_сторон=platok_kontroll.Узор_Сторон, Узор_углов=platok_kontroll.Узор_Углов,
            Узор_края=platok_kontroll.Узор_Края, Цветы_Орнамент=platok_kontroll.Цветы_Орнамент,
            Изображенный_Цветок_1=platok_kontroll.Изображённый_Цветок_1,
            Изображенный_Цветок_2=platok_kontroll.Изображённый_Цветок_2,
            Изображенный_Цветок_3=platok_kontroll.Изображённый_Цветок_3,
            Изображенный_Цветок_4=platok_kontroll.Изображённый_Цветок_4,
            Изображенный_Цветок_5=platok_kontroll.Изображённый_Цветок_5,
            Размер_Платка=platok_kontroll.Размер_Платка, Материал_Платка=platok_kontroll.Материал_Платка,
            Материал_Бахромы=platok_kontroll.Материал_Бахромы)
            session.add(platoch_eksemp)
            await session.commit()
            await session.close()
        except:
            raise HTTPException(status_code=500, detail="Проблема с БД при вставке данных")
        try:
            platok_dannye = []
            for j in range(len(dataframe.columns)):
                platok_rjad = platok_predstav[j] + " " + str(dataframe.iloc[i,j])
                platok_dannye.append(platok_rjad)
            await router.broker.publish(message="Добавлен новый платок", queue="PLATOKY")
            await router.broker.publish(message=f"{platok_dannye}", queue="PLATOKY")
            platok_vstavka.append(platok_dannye)
        except: raise HTTPException(status_code=500, detail="Проблема с брокером")
    return platok_vstavka, bityje_rjady
@app.post("/banda", summary="Platok",tags=["Платочная_Банда"])
async def insert_persona(platoch_persona: Annotated[Banda_Schema,Depends()]):
    try:
        banda_eksemp = Banda(id=platoch_persona.id, Гражданское_Имя=platoch_persona.Гражданское_Имя,
        Творческий_Псевдоним=platoch_persona.Творческий_Псевдоним,
        Описание_Творческой_Деятельности=platoch_persona.Описание_Творческой_Деятельности,
        Связь_Творчества_С_Павлопосадскими_Платками=platoch_persona.Связь_Творчества_С_Павлопосадскими_Платками,
        Ссылка_На_Инстаграм=platoch_persona.Ссылка_На_Инстаграм, Ссылка_На_ВК=platoch_persona.Ссылка_На_ВК,
        Ссылка_На_Ютуб=platoch_persona.Ссылка_На_Ютуб, Ссылка_На_Фейсбук=platoch_persona.Ссылка_На_Фейсбук,
        Ссылка_На_Телеграм=platoch_persona.Ссылка_На_Телеграм,
        Ссылка_На_Одноклассники=platoch_persona.Ссылка_На_Одноклассники,
        Ссылка_На_Яндекс_Дзен=platoch_persona.Ссылка_На_Яндекс_Дзен, Ссылка_На_Сайт=platoch_persona.Ссылка_На_Сайт,
        Адрес_Деятельности=platoch_persona.Адрес_Деятельности)
        session = session_factory()
        session.add(banda_eksemp)
        await session.commit()
        await session.close()
        #заяц включен
        try:
            await router.broker.publish(message="Добавлен новый персонаж", queue="PLATOKY")
            await router.broker.publish(message=f"{platoch_persona}", queue="PLATOKY")
            return platoch_persona
        except:
            raise HTTPException(status_code=500, detail="Проблема с брокером")
    except:
        raise HTTPException(status_code=500, detail="Проблема с базой данных")
def kostily_BD():
    # создать ДБ
    import psycopg2 as ps
    from psycopg2.errors import DuplicateDatabase as Oshibka
    from psycopg2 import sql
    connection = None
    try:
        print('~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~')
        print(Back.GREEN + Fore.BLACK + Style.BRIGHT + 'Создать базу Данных')
        databasename = os.getenv('DATABASENAME')
        connection = ps.connect(host="localhost", database="postgres", user="postgres", password=os.getenv("DBPASSWORD"),
                                port="5432")
        connection.autocommit = True
        cursor = connection.cursor()
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(databasename)))
        cursor.close()
        print(Back.LIGHTGREEN_EX + Fore.BLACK + Style.BRIGHT + 'БД успешно создана, моя Госпожа')
        print('~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~')
    except Oshibka:
        print('Такая БД уже есть, моя Госпожа!!!')
        print('~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~')
    finally:
        if connection:
            connection.close()
        if cursor:
            cursor.close()
async def create_platky():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
async def main():
    await create_platky()
    #init(autoreset=True)
    uvicorn.run("prilozhenije:app", reload=True, port=8000)
#@app.middleware("http")
#async def visitor_metrics(request:Request,call_next):
    #получаю IP пользователя
    #сlient_ip=request.client.host if request.client else None
    #resource_path=str(request.url)
    #resource_path_splitted=resource_path.split("/")
    #vremja=datetime.datetime.now()
    #response = await call_next(request)
    #vremja_2=datetime.datetime.now()
    #status_code = response.status_code
    #status_code = response.status_code
    #oper_time=vremja_2 - vremja
    #if "static" in resource_path_splitted:
        #return response
    #else:
        #message=f"время посещения -> {vremja}; ip пользователя -> {сlient_ip}; адрес ресурса -> {resource_path}; статус -> {status_code}; время исполнения ->{oper_time}"
        #async with broker:
            #await broker.publish(message=f"{message}", queue="PLATOKY")
        #return response
from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory="static"), name="static")
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],expose_headers="*")
#ЗАЯЦ ВКЛЮЧЕН
#from utils import photo
app.include_router(router)
if __name__ == "__main__":
    #asyncio.run(photo())
    asyncio.run(main())
#except:
#peremycka=(" ")
#soobhenije=("Данные не прошли валидацию, ошибка в строке")
#return soobhenije + peremycka + str(i+1)
