import asyncio
from io import BytesIO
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
from fastapi.responses import HTMLResponse
app = FastAPI()
from frontend import adminrouter
app.include_router(adminrouter,prefix="/admin")
load_dotenv(find_dotenv())
platoky_adress=os.getenv("PLATOKY_ADRESS")
#заяц включен
from faststream.rabbit.fastapi import RabbitBroker, RabbitRouter
broker = RabbitBroker(url=os.getenv("CLOUDAMQP_URL"))
router=RabbitRouter(url=os.getenv("CLOUDAMQP_URL"))
import datetime
import time
from fastapi import status, Response
from fastapi import BackgroundTasks
from fastui.forms import Textarea
#работа с базой данных
from sqlalchemy import  DateTime, String, Float, Column, Integer, func,Text, BIGINT
from sqlalchemy import  select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from psycopg2.errors import *
engine = create_async_engine(os.getenv("DBURL"),echo=True,max_overflow=5,pool_size=5)
session_factory = async_sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False)
from datamodels import Base,Otzyvy,Platoky,Symboly,Banda,Posechenije,Users, Publikacija,Seanss
from datamodels import RedMnoglosloyKonfig,RedDownCoatStoreAdress, RedShoesStoreAdress,RedShawlStoreAdress,Users_Confirmator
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
@app.post("/symboly", summary="Platok", tags=["Symboli"])
#@router.post("/symboly", summary="Platok",tags=["Symboli"])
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
            #await router.broker.publish(message=f"{symbol}", queue="PLATOKY")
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
#templates = Jinja2Templates(directory="templates")
import bcrypt
import uuid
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
#кролмк включен
#@router.post("/publikacija_vvod", summary="Publikacija",tags=["Publikacija"])
@app.post("/publikacija_vvod", summary="Publikacija",tags=["Publikacija"])
async def insert_publikacija(publikacija: Annotated[Publikacija_Schema,Depends()]):
    session=session_factory()
    publikacija_eksemp=Publikacija(Заголовок=publikacija.Заголовок,Тематика=publikacija.Тематика,Текст=publikacija.Текст)
    session.add(publikacija_eksemp)
    await session.commit()
    await session.close()
    return publikacija
#@router.post("/platoky_vvod", summary="Platok",tags=["Platok"])
@app.post("/platoky_vvod", summary="Platok",tags=["Platok"])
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
                    #await router.broker.publish(message="Добавлен новый платок", queue="PLATOKY")
                    #await router.broker.publish(message=f"{platok}", queue="PLATOKY")
                    return platok
                except: raise HTTPException(status_code=500, detail="Проблема с брокером")
            except: raise HTTPException(status_code=500, detail="Проблема с базой данных")
        else: raise HTTPException(status_code=428, detail="ID занят")
    else: raise HTTPException(status_code=428, detail="Такой платок уже есть")
@app.post("/platoky_vvod", summary="Platok",tags=["Platok"])
#кролмк включен
#@router.post("/platoky_grupovoy", summary="Platok",tags=["Platok"])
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
            #await router.broker.publish(message="Добавлен новый платок", queue="PLATOKY")
            #await router.broker.publish(message=f"{platok_dannye}", queue="PLATOKY")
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
            #await router.broker.publish(message="Добавлен новый персонаж", queue="PLATOKY")
            #await router.broker.publish(message=f"{platoch_persona}", queue="PLATOKY")
            return platoch_persona
        except:
            raise HTTPException(status_code=500, detail="Проблема с брокером")
    except:
        raise HTTPException(status_code=500, detail="Проблема с базой данных")
async def create_platky():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
async def main():
    await create_platky()
    #init(autoreset=True)
    uvicorn.run("prilozhenije:app", reload=True, port=8000)

#ЗАЯЦ ВКЛЮЧЕН
#from utils import photo
#app.include_router(router)
from fastui import prebuilt_html, FastUI,components
from fastui.events import GoToEvent
from fastapi.staticfiles import StaticFiles
app.mount("/static",StaticFiles(directory="static"),name="static")
CUSTOM_FONT_STYLE="""
<style>
@import url("https://slavonic.github.io/css/fonts.css");
body{font-family: 'Ponomar', sans-serif !important};
</style>
"""
@app.get('/gamajun/{path:path}')
async def gamajun_root() -> HTMLResponse:
    html=prebuilt_html(title='Твой путеводитель по Шалемании')
    html=html.replace('</head>',f'{CUSTOM_FONT_STYLE}</head>')
    return HTMLResponse(html)
@app.post('/gamajun/{path:path}')
async def gamajun_root2() -> HTMLResponse:
    return HTMLResponse(prebuilt_html(title='Твой путеводитель по Шалемании'))
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
@app.get("/api/gamajun/root", response_model=FastUI, response_model_exclude_none=True)
async def show_urok():
        return components.Div(class_name="d-flex flex-column align-items-center",
                              components=
        [components.Heading(text="ЧТО НАДОБНО, МОЙ ГОСПОДИН ?", level=3),
        components.Image(src="/static/charica1.jpg", width=340, height=520),
        components.Link(components=[components.Text(text="ПЛАТОЧНАЯ БАЗА ДАННЫХ")],on_click=GoToEvent(url="/gamajun/baza")),
        components.Link(components=[components.Text(text="СВЕДЕНИЯ О ХУДОЖНИКАХ ПАВЛОВОПОСАДСКОЙ МАНУФАКТУРЫ")],on_click=GoToEvent(url="/gamajun/hudozhniki")),
        components.Link(components=[components.Text(text="УРОК О КОЛОРИТАХ ПЛАТКОВ")],on_click=GoToEvent(url="/gamajun/koloriti")),
        components.Link(components=[components.Text(text="УРОК О СИМВОЛИКЕ ОРНАМЕНТА")],on_click=GoToEvent(url="/gamajun/symboli")),
        components.Link(components=[components.Text(text="ОСТАВИТЬ ОТЗЫВ О РАБОТЕ ПРИЛОЖЕНИЯ")],on_click=GoToEvent(url="/gamajun/otzyv")),
         components.Link(components=[components.Text(text="ЗАЙТИ В ПАНЕЛЬ РАЗРАБОТЧИКА")],on_click=GoToEvent(url="https://evfrosinija-b3f7142f3795.herokuapp.com"))],
                              )
@app.post("/api/gamajun/add",status_code=status.HTTP_201_CREATED)
async def insert_DB_platok_s_GrIntr(response:Response,background_task: BackgroundTasks,id: int = Form(),Название_Платка: str = Form(),
    Автор_Платка: str = Form(),Колорит_1: str = Form(), Колорит_2: str = Form(), Колорит_3: str= Form(),
    Колорит_4: str=Form(),Колорит_5: str=Form(),Узор_Темени: str=Form(),Узор_Сердцевины: str=Form(),
    Узор_Сторон: str=Form(),Узор_Углов:str=Form(),Узор_Края:str=Form(),Цветы_Орнамент:str=Form(),
    Изображённый_Цветок_1:str=Form(),Изображённый_Цветок_2:str=Form(),Изображённый_Цветок_3: str=Form(),
    Изображённый_Цветок_4: str=Form(),Изображённый_Цветок_5: str=Form(), Размер_Платка: str=Form(),
    Материал_Платка:str=Form(),Материал_Бахромы:str=Form()):
    platok_predstav = [str(id),Название_Платка,Автор_Платка,Колорит_1,Колорит_2, Колорит_3,Колорит_4,Колорит_5,Узор_Темени,
    Узор_Сердцевины,Узор_Сторон,Узор_Углов,Узор_Края, Цветы_Орнамент,Изображённый_Цветок_1,Изображённый_Цветок_2,
    Изображённый_Цветок_3, Изображённый_Цветок_4,Изображённый_Цветок_5,Размер_Платка,Материал_Платка,Материал_Бахромы]
    platok_label = ["id: ", "Название платка: ", "Автор платка: ", "Вариант окраски 1: ",
    "Вариант окраски 2: ", "Вариант окраски 3 ", "Вариант окраски 4: ", "Вариант окраски 5: ","Узор темени: ",
    "Узор сердцевины: ", "Узор сторон: ", "Узор углов: ", "Узор края: ","Соотношение цветов и узора: ",
    "Нарисованный цветок 1: ", "Нарисованный цветок 2: ","Нарисованный цветок 3: ", "Нарисованный цветок 4: ",
    "Нарисованный цветок 5: ","Размер платка: ", "Материал платка: ", "Материал бахромы: "]
    soobshenije = ""
    for i in range(len(platok_predstav)):
        soobshenije = soobshenije + platok_label[i] + " -> " + platok_predstav[i] + "; "
    #вывод тяжёлой задачи в фон
    #background_task.add_task(vstavka_platka,soobshenije,platok_predstav)
    try:
        session = session_factory()
        platoch_eksemp = Platoky(id=id,Название=Название_Платка,Автор=Автор_Платка, Колорит_1=Колорит_1,
        Колорит_2=Колорит_2, Колорит_3=Колорит_3,Колорит_4=Колорит_4, Колорит_5=Колорит_5,Узор_темени=Узор_Темени,
        Узор_сердцевины=Узор_Сердцевины,Узор_сторон=Узор_Сторон, Узор_углов=Узор_Углов,Узор_края=Узор_Края,
        Цветы_Орнамент=Цветы_Орнамент,Изображенный_Цветок_1=Изображённый_Цветок_1,
        Изображенный_Цветок_2=Изображённый_Цветок_2,Изображенный_Цветок_3=Изображённый_Цветок_3,
        Изображенный_Цветок_4=Изображённый_Цветок_4,Изображенный_Цветок_5=Изображённый_Цветок_5,
        Размер_Платка=Размер_Платка, Материал_Платка=Материал_Платка,
        Материал_Бахромы=Материал_Бахромы)
        session.add(platoch_eksemp)
        await session.commit()
        await session.close()
        try:
            async with broker:
                await broker.publish(message=f"{soobshenije}", queue="PLATOKY")
            try:
                response.status_code = status.HTTP_201_CREATED
                return RedirectResponse(url="https://feodosija-eb292e00e9e1.herokuapp.com/create.php",
                                                  status_code=301)
                # return components.FireEvent(event=GoToEvent(url="https://feodosija-eb292e00e9e1.herokuapp.com/zdarova.php"))
            except: HTTPException(status_code=500, detail="INTERNAL SERVER ERROR")
        except:
                raise HTTPException(status_code=500, detail="Проблема с брокером")
    except:
        raise HTTPException(status_code=500, detail="Проблема с БД при вставке данных")
class Otzyv(BaseModel):
    Ваше_имя: str =Field()
    Ваш_отзыв: str =Textarea(rows=5)
    Антибот_простое_число_от_1_до_100: int
from fastui.forms import fastui_form
#РЕГИСТРАЦИЯ ДАННЫХ
@app.post("/api/gamajun/makeotzyv", response_model=FastUI, response_model_exclude_none=True)
async def insert_DB_privycka_s_GrIntr(form:Annotated[Otzyv,fastui_form(Otzyv)]):
    if form.Антибот_простое_число_от_1_до_100 not in [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]:
        return [components.FireEvent(event=GoToEvent(url="/gamajun/403fail"))]
    if len(form.Ваш_отзыв)>2000 or len(form.Ваше_имя)>32:
        return [components.FireEvent(event=GoToEvent(url="/gamajun/426fail"))]
    indefikator=0
    tochnoje_vremja = str(datetime.now())
    vremja_dizain = tochnoje_vremja[:-10]
    otnetka_vremeni = int(time.time())
    from prilozhenije import Otzyvy
    try:
        Otzyv_eksmpr=Otzyvy(Индефикатор_Автора=indefikator,Автор_Отзыва=form.Ваше_имя,Текст_Отзыва=form.Ваш_отзыв,
                            Время_Записи_Отзыва=vremja_dizain,Секунды_Записи_Отзыва=otnetka_vremeni)
        session=session_factory()
        session.add(Otzyv_eksmpr)
        await session.commit()
        await session.close()
        return [components.FireEvent(event=GoToEvent(url="/api/gamajun/success"))]
    except:
        return [components.FireEvent(event=GoToEvent(url="/gamajun/500fail"))]
@app.get("/api/gamajun/success", response_model=FastUI, response_model_exclude_none=True)
async def Success():
    return components.Page(components=[components.Heading(text="Спасибо за отзыв", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@app.get("/api/gamajun/500fail", response_model=FastUI, response_model_exclude_none=True)
async def Server_Erorr():
    return components.Page(components=[components.Heading(text="Status 500: internal error", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@app.get("/api/gamajun/403fail", response_model=FastUI, response_model_exclude_none=True)
async def Fordidden_Fail():
    return components.Page(components=[components.Heading(text="Status 403: forbidden", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@app.get("/api/gamajun/426fail", response_model=FastUI, response_model_exclude_none=True)
async def Unsproccessable_Fail():
    return components.Page(components=[components.Heading(text="Status 426: unprocessable entity", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root"))],)
@app.get("/api/gamajun/otzyv", response_model=FastUI,response_model_exclude_none=True)
async def create_otzyv():
    return components.Page(components=
                            [components.Heading(text="Здесь можно оставить отзыв о работе сайта",level=2),
                             components.ModelForm(model=Otzyv,submit_url="api/gamajun/makeotzyv"),])
from attr.validators import max_len
from datetime import datetime
from zoneinfo import ZoneInfo
import time
tallinn_tz = ZoneInfo("Europe/Tallinn")
from fastapi import FastAPI, HTTPException,Request
from fastapi import Form
from fastapi import BackgroundTasks
from starlette.background import BackgroundTask as backgroundtask
from fastapi.responses import RedirectResponse
from fastui.components import FireEvent
from fastui.forms import Textarea
from pydantic import BaseModel,Field
from fastapi.responses import HTMLResponse
from fastui import FastUI, prebuilt_html, components as components
from fastui.components.display import DisplayMode,DisplayLookup
from fastui.events import GoToEvent, BackEvent, PageEvent
from prilozhenije import app
#gamajun=FastAPI()
#Форма обратной связи
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import os
from faststream.rabbit import RabbitBroker
broker=RabbitBroker(url=os.getenv("CLOUDAMQP_URL"))
engine = create_async_engine(os.getenv("DBURL"),echo=True,max_overflow=5,pool_size=5)
session_factory = async_sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False,autoflush=True)
from datamodels import Platoky,Platok_Schema,Posechenije
from fastapi import status, Response
async def DB_registr_visit(message:str):
    message_replace=message.replace("->",";")
    message_split=message_replace.split(";")
    session = session_factory()
    async with session:
        posechenije_eks=Posechenije(Время_Посещения=message_split[1],IP_пользователя=message_split[3],
                                    Адрес_ресурса=message_split[5],Статус=int(message_split[7]),
    Время_Исполнения=message_split[9])
        session.add(posechenije_eks)
        await session.commit()
        await session.close()

async def registr_visit(message:str):
    async with broker:
        await broker.publish(message=f"{message}", queue="PLATOKY")
    return
@app.post("/api/gamajun/add",status_code=status.HTTP_201_CREATED)
async def insert_DB_platok_s_GrIntr(response:Response,background_task: BackgroundTasks,id: int = Form(),Название_Платка: str = Form(),
    Автор_Платка: str = Form(),Колорит_1: str = Form(), Колорит_2: str = Form(), Колорит_3: str= Form(),
    Колорит_4: str=Form(),Колорит_5: str=Form(),Узор_Темени: str=Form(),Узор_Сердцевины: str=Form(),
    Узор_Сторон: str=Form(),Узор_Углов:str=Form(),Узор_Края:str=Form(),Цветы_Орнамент:str=Form(),
    Изображённый_Цветок_1:str=Form(),Изображённый_Цветок_2:str=Form(),Изображённый_Цветок_3: str=Form(),
    Изображённый_Цветок_4: str=Form(),Изображённый_Цветок_5: str=Form(), Размер_Платка: str=Form(),
    Материал_Платка:str=Form(),Материал_Бахромы:str=Form()):
    platok_predstav = [str(id),Название_Платка,Автор_Платка,Колорит_1,Колорит_2, Колорит_3,Колорит_4,Колорит_5,Узор_Темени,
    Узор_Сердцевины,Узор_Сторон,Узор_Углов,Узор_Края, Цветы_Орнамент,Изображённый_Цветок_1,Изображённый_Цветок_2,
    Изображённый_Цветок_3, Изображённый_Цветок_4,Изображённый_Цветок_5,Размер_Платка,Материал_Платка,Материал_Бахромы]
    platok_label = ["id: ", "Название платка: ", "Автор платка: ", "Вариант окраски 1: ",
    "Вариант окраски 2: ", "Вариант окраски 3 ", "Вариант окраски 4: ", "Вариант окраски 5: ","Узор темени: ",
    "Узор сердцевины: ", "Узор сторон: ", "Узор углов: ", "Узор края: ","Соотношение цветов и узора: ",
    "Нарисованный цветок 1: ", "Нарисованный цветок 2: ","Нарисованный цветок 3: ", "Нарисованный цветок 4: ",
    "Нарисованный цветок 5: ","Размер платка: ", "Материал платка: ", "Материал бахромы: "]
    soobshenije = ""
    for i in range(len(platok_predstav)):
        soobshenije = soobshenije + platok_label[i] + " -> " + platok_predstav[i] + "; "
    #вывод тяжёлой задачи в фон
    #background_task.add_task(vstavka_platka,soobshenije,platok_predstav)
    try:
        session = session_factory()
        platoch_eksemp = Platoky(id=id,Название=Название_Платка,Автор=Автор_Платка, Колорит_1=Колорит_1,
        Колорит_2=Колорит_2, Колорит_3=Колорит_3,Колорит_4=Колорит_4, Колорит_5=Колорит_5,Узор_темени=Узор_Темени,
        Узор_сердцевины=Узор_Сердцевины,Узор_сторон=Узор_Сторон, Узор_углов=Узор_Углов,Узор_края=Узор_Края,
        Цветы_Орнамент=Цветы_Орнамент,Изображенный_Цветок_1=Изображённый_Цветок_1,
        Изображенный_Цветок_2=Изображённый_Цветок_2,Изображенный_Цветок_3=Изображённый_Цветок_3,
        Изображенный_Цветок_4=Изображённый_Цветок_4,Изображенный_Цветок_5=Изображённый_Цветок_5,
        Размер_Платка=Размер_Платка, Материал_Платка=Материал_Платка,
        Материал_Бахромы=Материал_Бахромы)
        session.add(platoch_eksemp)
        await session.commit()
        await session.close()
        try:
            async with broker:
                await broker.publish(message=f"{soobshenije}", queue="PLATOKY")
            try:
                response.status_code = status.HTTP_201_CREATED
                return RedirectResponse(url="https://feodosija-eb292e00e9e1.herokuapp.com/create.php",
                                                  status_code=301)
                # return components.FireEvent(event=GoToEvent(url="https://feodosija-eb292e00e9e1.herokuapp.com/zdarova.php"))
            except: HTTPException(status_code=500, detail="INTERNAL SERVER ERROR")
        except:
                raise HTTPException(status_code=500, detail="Проблема с брокером")
    except:
        raise HTTPException(status_code=500, detail="Проблема с БД при вставке данных")
class Otzyv(BaseModel):
    Ваше_имя: str =Field()
    Ваш_отзыв: str =Textarea(rows=5)
    Антибот_простое_число_от_1_до_100: int
#РЕГИСТРАЦИЯ ДАННЫХ
@app.post("/api/gamajun/otzyvsubmit/",response_model=FastUI, response_model_exclude_none=True)
async def insert_DB_privycka_s_GrIntr(Ваше_имя: str = Form(), Ваш_отзыв: str= Form(), Антибот_простое_число_от_1_до_100:int= Form()):
    if Антибот_простое_число_от_1_до_100 not in [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]:
        return
    if len(Ваш_отзыв)>2000 or len(Ваше_имя)>32:
        return RedirectResponse(url="/gamajun/426fail",status_code=403)
    indefikator=0
    tochnoje_vremja = str(datetime.now())
    vremja_dizain = tochnoje_vremja[:-10]
    otnetka_vremeni = int(time.time())
    from prilozhenije import Otzyvy
    try:
        Otzyv_eksmpr=Otzyvy(Индефикатор_Автора=indefikator,Автор_Отзыва=Ваше_имя,Текст_Отзыва=Ваш_отзыв,
                            Время_Записи_Отзыва=vremja_dizain,Секунды_Записи_Отзыва=otnetka_vremeni)
        session=session_factory()
        session.add(Otzyv_eksmpr)
        await session.commit()
        await session.close()
        return RedirectResponse(url="/gamajun/success",status_code=307)
    except:
        return RedirectResponse(url="/gamajun/500fail",status_code=307)
@app.get("/api/gamajun/success/", response_model=FastUI, response_model_exclude_none=True)
async def Success():
    return components.Page(components=[components.Heading(text="Спасибо за отзыв", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@app.get("/api/gamajun/500fail", response_model=FastUI, response_model_exclude_none=True)
async def Server_Erorr():
    return components.Page(components=[components.Heading(text="Status 500: internal error", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@app.get("/api/gamajun/403fail", response_model=FastUI, response_model_exclude_none=True)
async def Fordidden_Fail():
    return components.Page(components=[components.Heading(text="Status 403: forbidden", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@app.get("/api/gamajun/426fail", response_model=FastUI, response_model_exclude_none=True)
async def Unsproccessable_Fail():
    return components.Page(components=[components.Heading(text="Status 426: unprocessable entity", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root"))],)
@app.get("/api/gamajun/otzyv", response_model=FastUI,response_model_exclude_none=True)
async def create_otzyv():
    return components.Page(components=
                            [components.Heading(text="Здесь можно оставить отзыв о работе сайта",level=2),
                             components.ModelForm(model=Otzyv,submit_url="/api/gamajun/otzyvsubmit/"),])

@app.get("/api/gamajun/root", response_model=FastUI, response_model_exclude_none=True)
async def show_urok():
        return components.Div(class_name="d-flex flex-column align-items-center",
                              components=
        [components.Heading(text="ЧТО НАДОБНО, МОЙ ГОСПОДИН ?", level=3),
        components.Image(src="static/charica1.jpg", width=340, height=520),
        components.Link(components=[components.Text(text="ПЛАТОЧНАЯ БАЗА ДАННЫХ")],on_click=GoToEvent(url="/gamajun/baza")),
        components.Link(components=[components.Text(text="СВЕДЕНИЯ О ХУДОЖНИКАХ ПАВЛОВОПОСАДСКОЙ МАНУФАКТУРЫ")],on_click=GoToEvent(url="/gamajun/hudozhniki")),
        components.Link(components=[components.Text(text="УРОК О КОЛОРИТАХ ПЛАТКОВ")],on_click=GoToEvent(url="/gamajun/koloriti")),
        components.Link(components=[components.Text(text="УРОК О СИМВОЛИКЕ ОРНАМЕНТА")],on_click=GoToEvent(url="/gamajun/symboli")),
        components.Link(components=[components.Text(text="ОСТАВИТЬ ОТЗЫВ О РАБОТЕ ПРИЛОЖЕНИЯ")],on_click=GoToEvent(url="/gamajun/otzyv")),
         components.Link(components=[components.Text(text="ЗАЙТИ В ПАНЕЛЬ РАЗРАБОТЧИКА")],on_click=GoToEvent(url="https://evfrosinija-b3f7142f3795.herokuapp.com"))],
                              )
#platoky Zlata Olshevskaja forma 3
class PlatochnaBaza(BaseModel):
    Название_Платка: str = Field(min_length=2, max_length=128)
    Фотография_1: str = Field(min_length=3, max_length=100)
class PlatochnaBazaNew(BaseModel):
    Автор: str = Field(min_length=2, max_length=32)
    Название: str = Field(min_length=2, max_length=128)
    Вид_Изделия: str = Field(min_length=3, max_length=100)
    Артикул: str = Field(min_length=3, max_length=100)
    Год_Создания: str = Field(min_length=3, max_length=100)
    Техника: str = Field(min_length=3, max_length=100)
    Материал: str = Field(min_length=3, max_length=100)
    Размер: str = Field(min_length=3, max_length=100)
    Примечание: str = Field(min_length=3, max_length=100)
    Фотография: str = Field(min_length=3, max_length=100)
class Merki(BaseModel):
    Название_Мерки: str = Field(min_length=2, max_length=512)
    Описание: str = Field(min_length=3, max_length=512)
    Фотография: str = Field(min_length=3, max_length=512)
data_merki=[Merki(Название_Мерки="Длина изделия по спинке",Описание="""В одиночку на самом себе замеряется от 7-го позвонка, 
опуская нить с тяжелым грузиком до звука падения этого грузика об пол; на другом человеке замеряется от ключной выемки до
пола. Следует учесть, что оптимальное расстояние от нижнего подола изделия до пола 3-5 см.""",Фотография="Семён Рыжов"),
Merki(Название_Мерки="Окружность груди", Описание="""Замеряется на глубоком вдохе, окружность ведётся по самой высокой точке груди""",
Фотография="ыыыы"),
Merki(Название_Мерки="Высота груди", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Высота бедёр", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Надгрудный объём", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Подгрудный объём", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Высота спинки до талии", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Объём бёдер", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Окружносьб шеи", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Ширина плеча", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Длина рукава", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Высота бедра", Описание="""ыыыы""",
                  Фотография="ыыыы"),
            ]
@app.get("/api/gamajun/merki",response_model=FastUI,response_model_exclude_none=True)
async def otris_merki():
    return components.Page(components=
                            [components.Heading(text="Таблица данных по меркам",level=1),
                            components.Table(data=data_merki,columns=[DisplayLookup(field="Название_Мерки",title="Название_Мерки",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Описание",title="Описание",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Фотография",title="Фотография",
                                                                                      mode=DisplayMode.markdown)
                                                                         ],),], class_name=" align-items-center fs-1 text-center")
from platoky_virtual_museum import data_platoky_new, data_platoky
@app.get("/api/gamajun/baza",response_model=FastUI,response_model_exclude_none=True)
async def otris_kolority():
    return components.Page(components=
                            [components.Heading(text="Таблица данных по платкам",level=1),
                            components.Table(data=data_platoky,columns=[DisplayLookup(field="Название_Платка",title="Название_Платка",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Фотография_1",title="Фотография_1",mode=DisplayMode.markdown),
                                                                         ],),], class_name=" align-items-center fs-1 text-center")
#d-flex flex-column
@app.get("/api/gamajun/baza2",response_model=FastUI,response_model_exclude_none=True)
async def otris_kolority():
    return components.Page(components=
                            [components.Heading(text="ТАБЛИЦА УЗОРОВ КИСТИ СЕМЁНА РЫЖОВА",level=1),
                            components.Table(data=data_platoky_new,columns=[DisplayLookup(field="Автор",title="Автор",mode=DisplayMode.markdown),
                                DisplayLookup(field="Название",title="Название",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Вид_Изделия",title="Вид изделия",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Артикул",title="Артикул",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Год_Создания",title="Год создания",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Техника",title="Техника",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Материал",title="Материал",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Размер",title="Размер",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Примечание",title="Примечание",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Фотография",title="Фотография",mode=DisplayMode.markdown),
                                                                         ],),], class_name=" align-items-center fs-6 text-center")
#class_name="fs-6 text-center"
@app.get("/api/gamajun/results", response_model=FastUI,response_model_exclude_none=True)
async def show_platoky():
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
    password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    cursor = connection.cursor()
    zapros = "SELECT * FROM ПППЛАТКИ ORDER BY id ASC ;"
    cursor.execute(zapros)
    vedomost=[]
    while True:
        next_row = cursor.fetchone()
        if next_row:
            platok_disp=Platok_Schema(id=next_row[0], Название_Платка = next_row[1], Автор_Платка= next_row[2],
            Колорит_1= next_row[3], Колорит_2= next_row[4], Колорит_3 = next_row[5], Колорит_4= next_row[6],
            Колорит_5= next_row[7], Узор_Темени= next_row[8], Узор_Сердцевины= next_row[9], Узор_Сторон= next_row[10],
            Узор_Углов= next_row[11], Узор_Края= next_row[12], Цветы_Орнамент=next_row[13],
            Изображённый_Цветок_1=next_row[14], Изображённый_Цветок_2=next_row[15], Изображённый_Цветок_3=next_row[16],
            Изображённый_Цветок_4=next_row[17], Изображённый_Цветок_5=next_row[18], Размер_Платка=next_row[19],
            Материал_Платка=next_row[20], Материал_Бахромы=next_row[21])
            vedomost.append(platok_disp)
        else:
            cursor.close()
            connection.close()
            return components.Page(components=
                            [components.Heading(text="Вот здесь платоки",level=3),
                             components.Table(data=vedomost),])
class Hudozhniki(BaseModel):
    Имя: str = Field(min_length=2, max_length=32)
    Фамилия: str = Field(min_length=2, max_length=64)
    #Фамилия_Художника_2: str = Field(min_length=2, max_length=32)
    Дата_Рождения: str = Field(min_length=10, max_length=16)
    Возраст_Лет: int
    Дата_Памяти: str = Field(min_length=2, max_length=32)
    Годовщина_Лет: int
    Известные_Узоры: str = Field(min_length=1, max_length=5000)
    Обсуждение_Творчества: str = Field(min_length=1, max_length=1000)
    Фотография_1: str = Field(min_length=3, max_length=100)
    Фотография_2: str = Field(min_length=3, max_length=100)
class Uzory_Kisti_Hudozhnika(BaseModel):
    Название_Узора: str = Field(min_length=4, max_length=840)
    Название_Узора_2: str = Field(min_length=4, max_length=840)
    Название_Узора_3: str = Field(min_length=4, max_length=840)
    Название_Узора_4: str = Field(min_length=4, max_length=840)
    #Фотография_Платка: str = Field(min_length=4, max_length=84)
    #Крупное_фото_платка: str = Field(min_length=4, max_length=84)
class Hudozhiniki_Photo_Telegram(BaseModel):
    Ссылка_Фото_Художника_1: str = Field(min_length=84, max_length=84)
    Ссылка_Фото_Художника_2: str = Field(min_length=84, max_length=84)
class Tradicii_Noshenija(BaseModel):
    Название_Традиции_1: str = Field(min_length=3, max_length=32)
    Название_Традиции_2: str = Field(min_length=3, max_length=32)
    Название_Традиции_3: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_1: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_2: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_3: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_4: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_5: str = Field(min_length=3, max_length=32)
    Историческая_Справка: str = Field(min_length=3, max_length=1000)
    Техника_Завязывания_Одевания: str = Field(min_length=3, max_length=32)
    Видео_1: str = Field(min_length=3, max_length=32)
    Видео_2: str = Field(min_length=3, max_length=32)
    Предназначение_1: str = Field(min_length=3, max_length=32)
    Предназначение_2: str = Field(min_length=3, max_length=32)
    Как_набрасывается_на_голову: str = Field(min_length=3, max_length=32)
    Способ_крепления_платка_1:str = Field(min_length=3, max_length=32)
    Способ_крепления_платка_2:str = Field(min_length=3, max_length=32)
    Принадлежность_исторической_эпохи:str = Field(min_length=3, max_length=32)
    Принадлежность_к_слоям_общества:str = Field(min_length=3, max_length=32)
class TablaTraktKolority(BaseModel):
    Трактовка_Таблица: str = Field(min_length=3, max_length=2000)
class TablaSymboly(BaseModel):
    Название_Символа: str = Field(min_length=3, max_length=32)
    Значение_Символа: str = Field(min_length=5, max_length=1000)
    Ассоциативная_Иллюстрация: str = Field(min_length=3, max_length=85)
    Символ_На_Платке: str = Field(min_length=5, max_length=85)
class TablaColority(BaseModel):
    Cтолбец_Колорита_1: str = Field(min_length=3, max_length=128)
    Cтолбец_Колорита_2: str = Field(min_length=3, max_length=128)
    Cтолбец_Колорита_3: str = Field(min_length=3, max_length=128)
    Cтолбец_Колорита_4: str = Field(min_length=3, max_length=128)
class TablaMnogosloy(BaseModel):
    Cтолбец_Многослойность_1: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_2: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_3: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_4: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_5: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_6: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_7: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_8: str = Field(min_length=3, max_length=512)
import fastui.events as events
smena_narjadov_upr=components.Div(components=
                             [
                                components.Div(components=[
                                     components.Text(text="_"),
                                     components.Text(text="_"),
                                     components.Text(text="_"),
                                     components.Text(text="_"),
                                 ], class_name="fs-5 d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_____________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ПУХОВИК")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="______________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_______________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_______________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ НИЖНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv"))
                                                         ],class_name="d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_"),
                                 ], class_name="fs-5 d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ПУХОВИК В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="__________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="__________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="___________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ НИЖНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv"))
                                                        ],class_name="d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_")
                                 ], class_name="fs-5 d-flex flex-column"),
                                 components.Div(components=[
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ПУХОВИК В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ НИЖНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv"))
                                 ], class_name="d-flex flex-column"),
                             ],class_name="d-flex flex-row")
nizn_navigacija=components.Navbar(start_links=[components.Link(
                components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),
                components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                                on_click=GoToEvent(url="/gamajun/otzyv")),
                components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                                on_click=GoToEvent(url="/gamajun/root")),
                components.Link(
                    components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                    on_click=GoToEvent(url="/gamajun/otzyv"))
            ], class_name="d-flex flex-column align-items-start  fs-3")
nizn_panel=components.Navbar(start_links=[components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),
components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),
components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),


        ],class_name="fs-3")
nizn_ssylki=components.Footer(links=[
                            components.Link(components=[components.Text(text="СМЕНИТЬ НИЖНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Link(components=[components.Text(text="СМЕНИТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Link(components=[components.Text(text="СМЕНИТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Link(components=[components.Text(text="СМЕНИТЬ ПУХОВИК/ВЕРХНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ НИЖНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(
                                    components=[components.Text(text="СМЕНИТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],
                                    on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ПУХОВИК/ВЕРХНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ НИЖНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(
                                    components=[components.Text(text="СМЕНИТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],
                                    on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ПУХОВИК/ВЕРХНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                            ],class_name="border-top d-flex flex-row fs-3"),
async def pustyshka():
    return components.Text(text="______________________"),
data_mnogosloy=[
#TablaMnogosloy(Cтолбец_Многослойность_1="Основное предназначение/Аксессуары",Cтолбец_Многослойность_2="Длительное нахождение вне помещения в холодное время года",Cтолбец_Многослойность_3="Пребывание в коллективе мало знакомых людей вне дома, для работы и учёбы",Cтолбец_Многослойность_4="Пребывание в коллективе мало знакомых людей вне дома, для работы и учёбы",Cтолбец_Многослойность_5="Пребывание в коллективе мало знакомых людей вне дома, для работы и учёбы",Cтолбец_Многослойность_6="---",Cтолбец_Многослойность_7="---",Cтолбец_Многослойность_8="---"),
TablaMnogosloy(Cтолбец_Многослойность_1=f"Зимняя шапка,норка:\n\n!""[сапожки](/static/mnogosloy-shapka-B.jpg)\n\nБрошь энтическая:\n\n!""[сапожки](static/mnogosloy-brosh-B.jpg)\n\nПояс:\n\n!""[сапожки](static/многослойность-пояс-зел.jpg)\n\nЗимняя обувь:\n\n!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_2="\n\nВерхний платок:\n\n!""[сапожки](static/mnogosloy-platok-zeleny-AAAA.jpg)\n\nНижний платок:\n\n!""[сапожки](static/mnogosloy-platok-zeleny-AAAA.jpg)\n\nШуба/пуховик:\n\n!""[сапожки](static/mnogosloy-puhan-zeleny-e.jpg)",Cтолбец_Многослойность_3="Верхнее платье/сарафан:\n\n!""[сапожки](static/mnogosloy-sarafan-2.jpg)\n\nНижнее платье:\n\n!""[сапожки](static/mnogosloy-platyje-2.jpg)",Cтолбец_Многослойность_4="Венец,ложный кокошник:\n\n!""[сапожки](static/mnogosloy-venec.jpg)\n\nКрепежные магнитики:\n\n!""[сапожки](static/mnogosloy-magnet.jpg)\n\nПоручи:\n\n!""[сапожки](static/mnogosloy-poruch.jpg)\n\nНабор колец:\n\n!""[сапожки](static/mnogosloy-kolca.jpg)\n\nПостолы:\n\n!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_5="Верхняя сорочка:\n\n!""[сапожки](static/mnogosloy-sorochka-B2.jpg)\n\nПоясок:\n\n!""[сапожки](static/mnogosloy-pojas-3.jpg)\n\nНижняя сорочка:\n\n!""[сапожки](static//mnogosloy-sorochka-A.jpg)",Cтолбец_Многослойность_6="!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_7="Верхний платок ->",Cтолбец_Многослойность_8="!""[сапожки](static/mnogosloy-plat-zelen-A.jpg)"),
]
@app.get("/api/gamajun/mnogosloy",response_model=FastUI,response_model_exclude_none=True)
async def otris_mnogosloy():
    return [components.PageTitle(text="Конструктор многослойных нарядов"),
        components.Navbar(start_links=[components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv"))
        ],class_name="fs-3 me-3"),
        components.Page(components=[
            components.Div(components=
            [
                components.Heading(text="~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", level=3),
            components.Heading(text="<--- Конструктор многослойных нарядов --->", level=3),
            components.Heading(text="~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", level=3)], class_name="d-flex flex-column align-items-center fs-4"),
                            components.Div(components=[components.Table(data=data_mnogosloy,columns=[
                                DisplayLookup(field="Cтолбец_Многослойность_1",title="Аксессуары 1",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_2",title="4ой, климатически-защитный:",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_3",title="3ий, внешний",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_4",title="Аксессуары 2",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_5",title="1-ый/2ой,нижний + Исподнее бельё", mode=DisplayMode.markdown)
                                                                    ],),],class_name="align-items-center fs-5"),

                            components.Div(components=
                             [
                                 components.Button(text="Оформить заказ на данный набор многослойной одежды",
                                                   on_click=events.GoToEvent(url="/gamajun/otzyv"),
                                                   class_name="btn btn-success fs-4"),
                                 components.Text(text="_____________________________"),
                                 components.Heading(
                                     text="Если что-то в данном комплекте Вас не устраивает, попробуйте заменить этот элемент одежды:",
                                     level=3),
                                 ], class_name="fs-4 d-flex flex-column align-items-center"),
            #smena_narjadov_upr,
            #nizn_navigacija,
            nizn_panel,
        ],
            class_name="align-items-center fs-5"),
            ]
from templates import nazv_symbolov, opis_symboli, traktovka_kolority, hudozhnik_0, hudozhnik_1, hudozhnik_2, hudozhnik_3
from templates import hudozhnik_4, hudozhnik_5,hudozhnik_6, hudozhnik_7, hudozhnik_8, hudozhnik_9, hudozhnik_10,hudozhnik_11
from templates import hudozhnik_12, hudozhnik_13,hudozhnik_14, hudozhnik_15, hudozhnik_16, hudozhnik_17,hudozhnik_18, hudozhnik_25
from templates import hudozhnik_19, hudozhnik_20,hudozhnik_21, hudozhnik_22,hudozhnik_23,hudozhnik_24, hudozhnik_26, Hudozhniky
from templates import uzor_hudozhnika0,uzor_hudozhnika1,uzor_hudozhnika2,uzor_hudozhnika3,uzor_hudozhnika4,uzor_hudozhnika5
from templates import uzor_hudozhnika6,uzor_hudozhnika7,uzor_hudozhnika8,uzor_hudozhnika9,uzor_hudozhnika10,uzor_hudozhnika11
from templates import uzor_hudozhnika12, uzor_hudozhnika13,uzor_hudozhnika14, uzor_hudozhnika15,  uzor_hudozhnika16
from templates import uzor_hudozhnika17, uzor_hudozhnika18,uzor_hudozhnika19, uzor_hudozhnika20,  uzor_hudozhnika21
from templates import uzor_hudozhnika22, uzor_hudozhnika23,uzor_hudozhnika24, uzor_hudozhnika25,  uzor_hudozhnika26
#,,uzor_hudozhnika10,uzor_hudozhnika11)
#hudozhik_23, hudozhik_24, hudozhik_25
from publikacija_template import publikacii_data
@app.get("/api/gamajun/mikroblog-vse",response_model=FastUI,response_model_exclude_none=True)
async def otris_mikroblog():
    return components.Page(components=
                           [    components.Navbar(start_links=[components.Link(
        components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
        on_click=GoToEvent(url="/gamajun/otzyv"),class_name="text-danger gap-3"),
                               components.Link(
                                   components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                   on_click=GoToEvent(url="/gamajun/otzyv"), class_name="text-danger gap-6"),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv"),class_name="text-danger gap-6"),
        components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                        on_click=GoToEvent(url="/gamajun/root"),class_name="text-danger gap-6"),
                               components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                                               on_click=GoToEvent(url="/gamajun/root"), class_name="text-danger gap-6"),
        components.Link(
            components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
            on_click=GoToEvent(url="/gamajun/otzyv"),class_name="text-danger")
    ],class_name="text-align: justify fs-4"),
                            components.Heading(text="Все публикации", level=2),
                            components.Table(data=publikacii_data,
                                             columns=[DisplayLookup(field="Малое_фото", title="Малое фото",mode=DisplayMode.markdown),
                                                 DisplayLookup(field="Дата_публикации", title="Дата публикации"),
                                                      DisplayLookup(field="Автор", title="Автор"),
                                                      DisplayLookup(field="Заголовок", title="Заголовок",
                                                                    mode=DisplayMode.markdown),
                                                      DisplayLookup(field="Тематика",
                                                                    title="Тематика",
                                                                    mode=DisplayMode.markdown),
                                                      DisplayLookup(field="Начало_текста",
                                                                    title="Начало текста",
                                                                    mode=DisplayMode.markdown),
                                                      DisplayLookup(field="Количество_просмотров",
                                                                    title="Количество просмотров",
                                                                    mode=DisplayMode.markdown),
                                                      DisplayLookup(field="Количество_лайков",
                                                                    title="Количество лайков",
                                                                    mode=DisplayMode.markdown),
                                                      DisplayLookup(field="Количество_комментариев",
                                                                    title="Количество комментариев",
                                                                    mode=DisplayMode.markdown),
                                                      ]), ],class_name="display: flex align-items: center fs-3 text-center")
@app.get("/api/gamajun/mikroblog",response_model=FastUI,response_model_exclude_none=True)
async def otris_mikroblog():
    elementy_bloga = []
    page_title = components.PageTitle(text="Платочный микроблог")
    elementy_bloga.append(page_title)
    fotocki=components.Div(components=[components.Image(src="/static/charica1.jpg", width=340, height=520),
                                       components.Image(src="/static/charica1.jpg", width=340, height=520),
                                       components.Image(src="/static/charica1.jpg", width=340, height=520)],class_name="gap-3 fs-4 d-flex flex-row align-items-center")
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    # создание интерфейса для sql запроса
    cursor = connection.cursor()
    zapros = "SELECT * FROM Публикация ORDER BY ID ASC;"
    cursor.execute(zapros)
    while True:
        next_row = cursor.fetchone()
        if next_row:
            rjad=[]
            for element in next_row:
                rjad.append(element)
            zagolov_post=rjad[1]
            tekst_post = rjad[3]
            publikacija = components.Div(components=[components.Heading(text=str(zagolov_post), level=2),
                                                   components.Paragraph(text=str(tekst_post))], class_name="width: 1000px")
            elementy_bloga.append(fotocki)
            elementy_bloga.append(publikacija)
        else:
            break
    cursor.close()
    connection.close()
    # return components.Page(components=[components.PageTitle(text="Платочный микроблог"),
    # components.Heading(text=str(zagolov_post),level=2),
    # components.Paragraph(text=str(tekst_post)),
    # ],class_name="fs-3")
    return elementy_bloga
foto_hudozhniki_telegr=[]
data_uzory_12=[
    Uzory_Kisti_Hudozhnika(Название_Узора="Финист-ясный сокол(1985)",
    Название_Узора_2="Царевна-Лягушка",
    Название_Узора_3="Царевна-Несмеяна",
    Название_Узора_4="Ах ты, душенька, красна девица(1990)"),
    Uzory_Kisti_Hudozhnika(Название_Узора="Бал у Лариных(1989)",
                           Название_Узора_2="Барышня",
                           Название_Узора_3="Бесприданница(1990)",
                           Название_Узора_4="Злато-серебро(1990)"),
    Uzory_Kisti_Hudozhnika(Название_Узора="Старый романс(1988)",
                           Название_Узора_2="Подмосковная краса",
                           Название_Узора_3="Сударушка",
                           Название_Узора_4="Царская невеста(1990)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Аметист",
                           Название_Узора_2="Златые горы",
                           Название_Узора_3="Малахит",
                           Название_Узора_4="Сиреневый туман"),
Uzory_Kisti_Hudozhnika(Название_Узора="Фаберже",
                           Название_Узора_2="850 лет Москвы",
                           Название_Узора_3="Вернисаж (1990)",
                           Название_Узора_4="Вдохновенье(1989)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Возьмемся за руки, друзья(1989)",
                           Название_Узора_2="Вариант (1982)",
                           Название_Узора_3="Дездемона (1989)",
                           Название_Узора_4="Дивертисмент (1989)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Ещё не вечер (1987)",
                           Название_Узора_2="Золотой улей",
                           Название_Узора_3="Зрелый возраст",
                           Название_Узора_4="Именины"),
Uzory_Kisti_Hudozhnika(Название_Узора="Кадриль(1987)",
                           Название_Узора_2="----",
                           Название_Узора_3="Кармен",
                           Название_Узора_4="Кураж"),
Uzory_Kisti_Hudozhnika(Название_Узора="Лёд и пламень(1987)",
                           Название_Узора_2="Лет до ста расти нам до старости (1988)",
                           Название_Узора_3="Маскарад(Лермонтов)(1987)",
                           Название_Узора_4="Мир дому твоему (1987)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Набат(1989)",
                           Название_Узора_2="Оружейная палата",
                           Название_Узора_3="Парадокс",
                           Название_Узора_4="Покой(1989)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Последний парад",
                           Название_Узора_2="Приз",
                           Название_Узора_3="Раздумье(1987)",
                           Название_Узора_4="Сказки Шахерезады"),
Uzory_Kisti_Hudozhnika(Название_Узора="Фольклор",
                           Название_Узора_2="Весна, весна, пора любви",
                           Название_Узора_3="Мороз и Солнце, день чудесный",
                           Название_Узора_4="Осенняя пора, очей очарованье"),
Uzory_Kisti_Hudozhnika(Название_Узора="Ох, лето красное, любил бы я тебя",
                           Название_Узора_2="Вологда",
                           Название_Узора_3="Воспоминания о Нагасаки",
                           Название_Узора_4="Деревенский гостинец"),
Uzory_Kisti_Hudozhnika(Название_Узора="Мурсия",
                           Название_Узора_2="Оазис(1984)",
                           Название_Узора_3="Осанна",
                           Название_Узора_4="Розовый перекат(Иваново-город первого совета)(1980)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Северная Пальмира",
                           Название_Узора_2="Бирюзовое колечко(1986)",
                           Название_Узора_3="Гранатовый браслет(1986)",
                           Название_Узора_4="Жемчужное ожерелье(1986)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Медальон(1986)",
                           Название_Узора_2="Розовая диадема(1986)",
                           Название_Узора_3="Серебряная музыка(1987)",
                           Название_Узора_4="Балаганчик"),
Uzory_Kisti_Hudozhnika(Название_Узора="Карусель",
                           Название_Узора_2="Петрушка",
                           Название_Узора_3="Ярмарка",
                           Название_Узора_4="В сто сорок солнц закат сиял"),
Uzory_Kisti_Hudozhnika(Название_Узора="Полдень",
                           Название_Узора_2="Сказки ночи",
                           Название_Узора_3="Алёнушка",
                           Название_Узора_4="Аленький цветочек"),
Uzory_Kisti_Hudozhnika(Название_Узора="Прекрасная",
                           Название_Узора_2="Емеля",
                           Название_Узора_3="Каменный цветок(1985)",
                           Название_Узора_4="Ковер - самолёт"),
Uzory_Kisti_Hudozhnika(Название_Узора="Кощево царство(1985)",
                           Название_Узора_2="Снегурочка",
                           Название_Узора_3="----",
                           Название_Узора_4="----"),
]

shapka_kolority=[
TablaTraktKolority(Трактовка_Таблица=traktovka_kolority[0]),
TablaTraktKolority(Трактовка_Таблица=traktovka_kolority[1]),
TablaTraktKolority(Трактовка_Таблица=traktovka_kolority[2])
]
data_symboli=[
    TablaSymboly(Название_Символа=nazv_symbolov[0],Значение_Символа=opis_symboli[0], Ассоциативная_Иллюстрация="![Прямой_крест](static/muzh.jpg)",Символ_На_Платке="![Прямой_крест](static/prjamoykrest13.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[1],Значение_Символа=opis_symboli[1], Ассоциативная_Иллюстрация="![Прямой_крест](static/zhenaaa.jpg)",Символ_На_Платке="![Косой_крест](static/prjamoykrest12.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[2],Значение_Символа=opis_symboli[2], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Квадрат](static/prjamoykrest16.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[3],Значение_Символа=opis_symboli[3], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Ромб](static/prjamoykrest17.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[4],Значение_Символа=opis_symboli[4], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Восьмиугольник](static/prjamoykrest18.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[5],Значение_Символа=opis_symboli[5], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Круг](static/prjamoykrest19.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[6],Значение_Символа=opis_symboli[6], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Алатырь](static/prjamoykrest20.jpg)")
]
data_koloryty=[
TablaColority(Cтолбец_Колорита_1="Зелёный!""[Прямой_крест](static/zeleny.jpg)",
                Cтолбец_Колорита_2="Лунный!""[Прямой_крест](static/luna.jpg)",
                Cтолбец_Колорита_3="Бирюзовый!""[Прямой_крест](static/pokrov.jpg)",
                Cтолбец_Колорита_4="Кремовый!""[Лимонный](static/krem.jpg)"),

TablaColority(Cтолбец_Колорита_1="Синий!""[Прямой_крест](static/tayna.jpg)",
                Cтолбец_Колорита_2="Черный!""[Прямой_крест](static/prjamoykrest20.jpg)",
                Cтолбец_Колорита_3="Красный!""[Прямой_крест](static/kraski.jpg)",
                Cтолбец_Колорита_4="Белый!""[Прямой_крест](static/bely.jpg)"),
TablaColority(Cтолбец_Колорита_1="Фиолетоый""![Прямой_крест](static/fiolet.jpg)",
                Cтолбец_Колорита_2="Бордовый""![Бордовый](static/bordoviy.jpg)",
                Cтолбец_Колорита_3="Оранжевый""![Прямой_крест](static/oranz.jpg)",
                Cтолбец_Колорита_4="Розовый!""[Прямой_крест](static/pozovy.jpg)"),
TablaColority(Cтолбец_Колорита_1="Серый!""[Прямой_крест](static/serost.jpg)",
                Cтолбец_Колорита_2="Коричневый""![Бордовый](static/tayna2.jpg)",
                Cтолбец_Колорита_3="Жёлтый!""[Прямой_крест](static/zholt.jpg)",
                Cтолбец_Колорита_4="Голубой!""[Прямой_крест](static/lazuri.jpg)")
]
#"Черный!""[Прямой_крест](static/prjamoykrest20.jpg)"
#"Синий!""[Прямой_крест](static/tayna.jpg)"
#"Зелёный!""[Прямой_крест](static/zeleny.jpg)"
#"Фиолетоый""![Прямой_крест](static/fiolet.jpg)"
#"Оранжевый""![Прямой_крест](static/oranz.jpg)"
#"Оранжевый""![Прямой_крест](static/oranz.jpg)"
#"Жёлтый!""[Прямой_крест](static/zholt.jpg)"
#берём сущность художника и делаем представление для отображения
from templates import Hudozhniky
data_hudozhniky=[]
for hudozhnik in Hudozhniky:
    try:
        vozrast_hudozhnika=2026-int((str(hudozhnik[2])[6:]))
    except ValueError:
        vozrast_hudozhnika ="0"
    try:
        godovzhina_hudozhnika = 2026 - int((str(hudozhnik[3])[6:]))
    except ValueError:
        godovzhina_hudozhnika="0"
    predstav_hudozhnika=Hudozhniki(Имя=hudozhnik[0],Фамилия=hudozhnik[1],Дата_Рождения=hudozhnik[2],Возраст_Лет=vozrast_hudozhnika,
    Дата_Памяти=hudozhnik[3],Годовщина_Лет= godovzhina_hudozhnika,Известные_Узоры=hudozhnik[7],Обсуждение_Творчества=hudozhnik[6],
    Фотография_1=hudozhnik[5],Фотография_2=hudozhnik[4])
    data_hudozhniky.append(predstav_hudozhnika)
#фабрика представлений узоров платков
grupi_uzory=[]
for i in range(13):
    data_uzory = []
    zapolnenije = "----"
    predstav_uzora = Uzory_Kisti_Hudozhnika(
        Название_Узора= zapolnenije,
        Название_Узора_2=zapolnenije,
        Название_Узора_3=zapolnenije,
        Название_Узора_4= zapolnenije)
    data_uzory.append(predstav_uzora)
    grupi_uzory.append(data_uzory)
from templates import Uzory
for personal_uzory in Uzory:
    data_uzory = []
    predstav_uzora=[]
    split_uzory = personal_uzory.split(",")
    del split_uzory[-1]
    zapolnenije = "----"
    if len(split_uzory) % 4 == 3:
        split_uzory.append(zapolnenije)
    if len(split_uzory) % 4 == 2:
        split_uzory.append(zapolnenije)
        split_uzory.append(zapolnenije)
    if len(split_uzory) % 4 == 1:
        split_uzory.append(zapolnenije)
        split_uzory.append(zapolnenije)
        split_uzory.append(zapolnenije)
    norm_dlina=int(len(split_uzory)/4)
    for i in range(norm_dlina
                   ):
        predstav_uzora=Uzory_Kisti_Hudozhnika(
            Название_Узора=split_uzory[0+i*4],
            Название_Узора_2=split_uzory[1+i*4],
            Название_Узора_3=split_uzory[2+i*4],
            Название_Узора_4=split_uzory[3+i*4])
        data_uzory.append(predstav_uzora)
    grupi_uzory.append(data_uzory)
data_uzory = []
zapolnenije = "----"
predstav_uzora = Uzory_Kisti_Hudozhnika(
    Название_Узора= zapolnenije,
    Название_Узора_2=zapolnenije,
    Название_Узора_3=zapolnenije,
    Название_Узора_4= zapolnenije)
data_uzory.append(predstav_uzora)
grupi_uzory.append(data_uzory)
data_hudozhniki=[Hudozhniki(Имя=hudozhnik_0[0],Фамилия=hudozhnik_0[1],Дата_Рождения=hudozhnik_0[2],Возраст_Лет=2026-int((str(hudozhnik_0[2])[6:])),
Дата_Памяти=hudozhnik_0[3],Годовщина_Лет=2026-int((str(hudozhnik_0[3])[6:])),Известные_Узоры=uzor_hudozhnika0,Обсуждение_Творчества=hudozhnik_0[6],
Фотография_1="![Слащева1](static/slazhevaAA.jpg)",Фотография_2="![Слащева22](static/slazheva222.jpg)"),
Hudozhniki(Имя=hudozhnik_1[0],Фамилия=hudozhnik_1[1],Дата_Рождения=hudozhnik_1[2],Возраст_Лет=2026-int((str(hudozhnik_1[2])[6:])),
Дата_Памяти=hudozhnik_1[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika1,Обсуждение_Творчества=hudozhnik_1[6],
Фотография_1="![Слащева1](static/сотская111.jpg)",Фотография_2="![Слащева22](static/сотская111.jpg)"),
Hudozhniki(Имя=hudozhnik_2[0],Фамилия=hudozhnik_2[1],Дата_Рождения=hudozhnik_2[2],Возраст_Лет=0,
Дата_Памяти=hudozhnik_2[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika2,Обсуждение_Творчества=hudozhnik_2[6],
Фотография_1="![Слащева1](static/postigovA.jpg)",Фотография_2="![Слащева22](static/postigovB.jpg)"),
Hudozhniki(Имя=hudozhnik_3[0],Фамилия=hudozhnik_3[1],Дата_Рождения=hudozhnik_3[2],Возраст_Лет=0,Дата_Памяти=hudozhnik_3[3],Годовщина_Лет=0,
Известные_Узоры=uzor_hudozhnika3,Обсуждение_Творчества=hudozhnik_3[6],
Фотография_1="![Слащева1](static/sozinovaA.jpg)",Фотография_2="![Слащева22](static/sozinovaB.jpg)"),
Hudozhniki(Имя=hudozhnik_4[0],Фамилия=hudozhnik_4[1],Дата_Рождения=hudozhnik_4[2],Возраст_Лет=0,Дата_Памяти=hudozhnik_4[3],Годовщина_Лет=0,
Известные_Узоры=uzor_hudozhnika4,Обсуждение_Творчества=hudozhnik_4[6],
Фотография_1="![Слащева1](static/shtyhin-001.jpg)",Фотография_2="![Слащева22](static/shtyhin2.jpg)"),
Hudozhniki(Имя=hudozhnik_5[0], Фамилия=hudozhnik_5[1],Дата_Рождения=hudozhnik_5[2], Возраст_Лет=0,Дата_Памяти=hudozhnik_5[3],Годовщина_Лет=0,
Известные_Узоры=uzor_hudozhnika5,Обсуждение_Творчества=hudozhnik_5[6],
Фотография_1="![Слащева1](static/utkina.jpg)", Фотография_2="![Слащева1](static/utkina.jpg)"),
Hudozhniki(Имя=hudozhnik_6[0], Фамилия=hudozhnik_6[1],Дата_Рождения=hudozhnik_6[2], Возраст_Лет=0,Дата_Памяти=hudozhnik_6[3],
Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika6,Обсуждение_Творчества=hudozhnik_6[6],
Фотография_1="![hudozhnik61](static/krasnonosovaAA.jpg)",Фотография_2="![hudozhnik62](static/krasnonosovaBB.jpg)"),
Hudozhniki(Имя=hudozhnik_7[0], Фамилия=hudozhnik_7[1],Дата_Рождения=hudozhnik_7[2],Возраст_Лет=0,Дата_Памяти=hudozhnik_6[3],
Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika7,Обсуждение_Творчества=hudozhnik_7[6],Фотография_1="![Красноносова1](static/muravjova1.jpg)",
Фотография_2="![Красноносова2](static/muravjova2.jpg)"),
Hudozhniki(Имя=hudozhnik_8[0], Фамилия=hudozhnik_8[1],Дата_Рождения=hudozhnik_8[2],Возраст_Лет=2026-int((str(hudozhnik_8[2])[6:])),
Дата_Памяти=hudozhnik_8[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika8,Обсуждение_Творчества=hudozhnik_8[6],
Фотография_1="![Красноносова1](static/makaganchuk2.jpg)",Фотография_2="![Красноносова2](static/makaganchuk.jpg)"),
Hudozhniki(Имя=hudozhnik_9[0], Фамилия=hudozhnik_9[1],Дата_Рождения=hudozhnik_9[2], Возраст_Лет=0,
Дата_Памяти=hudozhnik_9[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika9,Обсуждение_Творчества=hudozhnik_9[6],
Фотография_1="![Красноносова1](static/safonova.jpg)",Фотография_2="![Красноносова1](static/safonova2.jpg)"),
Hudozhniki(Имя=hudozhnik_10[0], Фамилия=hudozhnik_10[1],Дата_Рождения=hudozhnik_10[2],Возраст_Лет=2026-int((str(hudozhnik_10[2])[6:])),
Дата_Памяти=hudozhnik_10[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika10,Обсуждение_Творчества=hudozhnik_10[6],
Фотография_1="![Красноносова2](static/rogatov.jpg)",Фотография_2="![Красноносова2](static/rogatov2.jpg)"),
Hudozhniki(Имя=hudozhnik_11[0], Фамилия=hudozhnik_11[1],Дата_Рождения=hudozhnik_11[2],Возраст_Лет=2026-int((str(hudozhnik_11[2])[6:])),
Дата_Памяти=hudozhnik_11[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika11,Обсуждение_Творчества=hudozhnik_11[6],
Фотография_1="![Красноносова2](static/sholohova.jpg)",Фотография_2="![Красноносова2](static/sholohova2.jpg)"),
Hudozhniki(Имя=hudozhnik_12[0], Фамилия=hudozhnik_12[1],Дата_Рождения=hudozhnik_12[2], Возраст_Лет=2026-int((str(hudozhnik_12[2])[6:])),
Дата_Памяти=hudozhnik_12[3],Годовщина_Лет=2026-int((str(hudozhnik_12[3])[6:])),Известные_Узоры=uzor_hudozhnika12,Обсуждение_Творчества=hudozhnik_12[6],
Фотография_1="![Красноносова2](static/olshevskaja.jpg)",Фотография_2="![Красноносова2](static/olshevskaja2.jpg)"),
Hudozhniki(Имя=hudozhnik_13[0], Фамилия=hudozhnik_13[1], Дата_Рождения=hudozhnik_13[2],Возраст_Лет=2026-int((str(hudozhnik_13[2])[6:])),
Дата_Памяти=hudozhnik_13[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika13,Обсуждение_Творчества=hudozhnik_13[6],
Фотография_1="![Красноносова2](static/kutuzov2.jpg)",Фотография_2="![Красноносова2](static/kutuzov22.jpg)"),
Hudozhniki(Имя=hudozhnik_14[0], Фамилия=hudozhnik_14[1], Дата_Рождения=hudozhnik_14[2],Возраст_Лет=2026-int((str(hudozhnik_14[2])[6:])),
Дата_Памяти=hudozhnik_14[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika14,Обсуждение_Творчества=hudozhnik_14[6],
Фотография_1="![Красноносова2](static/nemeshaeva2.jpg)",Фотография_2="![Красноносова2](static/nemeshaeva22.jpg)"),
Hudozhniki(Имя=hudozhnik_15[0],Фамилия=hudozhnik_15[1],Дата_Рождения=hudozhnik_15[2],Возраст_Лет=2026-int((str(hudozhnik_15[2])[6:])),
Дата_Памяти=hudozhnik_15[3],Годовщина_Лет=2026-int((str(hudozhnik_15[3])[6:])),Известные_Узоры=uzor_hudozhnika15,Обсуждение_Творчества=hudozhnik_15[6],
Фотография_1="![Красноносова2](static/abolihinB.JPG)",Фотография_2="![Красноносова2](static/abolihin1.png)"),
Hudozhniki(Имя=hudozhnik_16[0], Фамилия=hudozhnik_16[1],Дата_Рождения=hudozhnik_16[2],Возраст_Лет=2026-int((str(hudozhnik_16[2])[6:])),
Дата_Памяти=hudozhnik_16[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika16,Обсуждение_Творчества=hudozhnik_16[6],
Фотография_1="![Красноносова2](static/favoritova.jpg)",Фотография_2="![Красноносова2](static/favoritova2.jpg)"),
Hudozhniki(Имя=hudozhnik_17[0], Фамилия=hudozhnik_17[1],Дата_Рождения=hudozhnik_17[2],Возраст_Лет=2026-int((str(hudozhnik_17[2])[6:])),
Дата_Памяти=hudozhnik_17[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika17,Обсуждение_Творчества=hudozhnik_17[6],
Фотография_1="![Красноносова2](static/suharevskaja1.jpg)",Фотография_2="![Красноносова2](static/suharevskajaA.jpg)"),
Hudozhniki(Имя=hudozhnik_18[0], Фамилия=hudozhnik_18[1],Дата_Рождения=hudozhnik_18[2],Возраст_Лет=2026-int((str(hudozhnik_18[2])[6:])),
Дата_Памяти=hudozhnik_18[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika18,Обсуждение_Творчества=hudozhnik_18[6],
Фотография_1="![Красноносова2](static/zukova.jpg)",Фотография_2="![Красноносова2](static/zukova2.JPG)"),
Hudozhniki(Имя=hudozhnik_19[0], Фамилия=hudozhnik_19[1],Дата_Рождения=hudozhnik_19[2],Возраст_Лет=2026-int((str(hudozhnik_19[2])[6:])),
Дата_Памяти=hudozhnik_19[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika19,Обсуждение_Творчества=hudozhnik_19[6],
Фотография_1="![Красноносова2](static/fadeevaA.jpg)",Фотография_2="![Красноносова2](static/fadeevaB.jpg)"),
Hudozhniki(Имя=hudozhnik_20[0], Фамилия=hudozhnik_20[1],Дата_Рождения=hudozhnik_20[2],Возраст_Лет=2026-int((str(hudozhnik_20[2])[6:])),
Дата_Памяти=hudozhnik_20[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika20,Обсуждение_Творчества=hudozhnik_20[6],
Фотография_1="![Красноносова2](static/dadonov.jpg)",Фотография_2="![Красноносова2](static/dadonov2.jpg)"),
Hudozhniki(Имя=hudozhnik_21[0], Фамилия=hudozhnik_21[1],Дата_Рождения=hudozhnik_21[2],Возраст_Лет=2026-int((str(hudozhnik_21[2])[6:])),
Дата_Памяти=hudozhnik_21[3],Годовщина_Лет=2026-int((str(hudozhnik_21[3])[6:])),Известные_Узоры=uzor_hudozhnika21,Обсуждение_Творчества=hudozhnik_21[6],
Фотография_1="![Красноносова2](static/zubritski.jpg)",Фотография_2="![Красноносова2](static/zubritskiB.jpg)"),
Hudozhniki(Имя=hudozhnik_22[0], Фамилия=hudozhnik_22[1],Дата_Рождения=hudozhnik_22[2],Возраст_Лет=2026-int((str(hudozhnik_22[2])[6:])),
Дата_Памяти=hudozhnik_22[3],Годовщина_Лет=2026-int((str(hudozhnik_22[3])[6:])),Известные_Узоры=uzor_hudozhnika22,Обсуждение_Творчества=hudozhnik_22[6],
Фотография_1="![Красноносова2](static/regunova1.jpg)",Фотография_2="![Красноносова2](static/regunova2.JPG)"),
Hudozhniki(Имя=hudozhnik_23[0], Фамилия=hudozhnik_23[1],Дата_Рождения=hudozhnik_23[2],Возраст_Лет=2026-int((str(hudozhnik_23[2])[6:])),
Дата_Памяти=hudozhnik_23[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika23,Обсуждение_Творчества=hudozhnik_23[6],
Фотография_1="![Красноносова2](static/litvinova1.jpg)",Фотография_2="![Красноносова2](static/litvinova2.jpg)"),
Hudozhniki(Имя=hudozhnik_24[0], Фамилия=hudozhnik_24[1],Дата_Рождения=hudozhnik_24[2],Возраст_Лет=2026-int((str(hudozhnik_24[2])[6:])),
Дата_Памяти=hudozhnik_24[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika24,Обсуждение_Творчества=hudozhnik_24[6],
Фотография_1="![Красноносова2](static/belokurA.jpg)",Фотография_2="![Красноносова2](static/belokur21.jpg)"),
Hudozhniki(Имя=hudozhnik_25[0], Фамилия=hudozhnik_25[1],Дата_Рождения=hudozhnik_25[2],Возраст_Лет=2026-int((str(hudozhnik_25[2])[6:])),
Дата_Памяти=hudozhnik_25[3],Годовщина_Лет=2026-int((str(hudozhnik_25[3])[6:])),Известные_Узоры=uzor_hudozhnika25,Обсуждение_Творчества=hudozhnik_25[6],
Фотография_1="![Красноносова2](static/zinovjeva2.jpg)",Фотография_2="![Красноносова2](static/zinovjeva.jpg)"),
Hudozhniki(Имя=hudozhnik_26[0], Фамилия=hudozhnik_26[1],Дата_Рождения=hudozhnik_26[2],Возраст_Лет=2026-int((str(hudozhnik_26[2])[6:])),
Дата_Памяти=hudozhnik_26[3],Годовщина_Лет=2026-int((str(hudozhnik_26[3])[6:])),Известные_Узоры=uzor_hudozhnika26,Обсуждение_Творчества=hudozhnik_26[6],
Фотография_1="![Красноносова2](static/ryzov111.jpg)",Фотография_2="![Красноносова2](static/ryzov2.jpg)"),
]
@app.get("/api/gamajun/symboli",response_model=FastUI,response_model_exclude_none=True)
async def otris_symboli():
    return components.Page(components=
                            [components.Heading(text="Значение символов на платке",level=3),
                            components.Table(data=data_symboli,columns=[DisplayLookup(field="Название_Символа",title="Название_Символа"),
                                                                        DisplayLookup(field="Значение_Символа",title="Значение_Символа"),
                                                                        DisplayLookup(field="Символ_На_Платке",title="Символ_На_Платке",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Ассоциативная_Иллюстрация",title="Ассоциативная_Иллюстрация",
                                                                                      mode=DisplayMode.markdown)
                                                                         ]),])
@app.get("/api/gamajun/koloriti",response_model=FastUI,response_model_exclude_none=True)
async def otris_kolority():
    return components.Page(components=
                            [components.Heading(text="Таблица колоритов платков",level=3),
                             #components.Table(data=shapka_kolority, columns=[
                                 #DisplayLookup(field="Трактовка_Таблица", title=""),
                             #]),
                            components.Paragraph(text=traktovka_kolority[0]),
                            components.Paragraph(text=traktovka_kolority[1]),
                            components.Paragraph(text=traktovka_kolority[2]),
                            components.Table(data=data_koloryty,columns=[DisplayLookup(field="Cтолбец_Колорита_1",title="",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Cтолбец_Колорита_2",title="",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Cтолбец_Колорита_3",title="",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Cтолбец_Колорита_4",title="",mode=DisplayMode.markdown),
                                                                         ],),])
@app.get("/api/gamajun/hudozhniki",response_model=FastUI,response_model_exclude_none=True)
async def otris_hudozhnik():
    return components.Div(class_name="fs-1 text-center",
                        components=
                          [components.Heading(text="Данные художников", level=1),
                            components.Table(data=data_hudozhniki, columns=[
                                DisplayLookup(field="Имя", title="Имя",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фамилия", title="Фамилия",mode=DisplayMode.markdown),
                                DisplayLookup(field="Дата_Рождения", title="Дата Рождения"),
                                DisplayLookup(field="Возраст_Лет", title="Возраст"),
                                DisplayLookup(field="Дата_Памяти", title="Дата Памяти"),
                                DisplayLookup(field="Годовщина_Лет",title="Годовщина"),
                                DisplayLookup(field="Известные_Узоры", title="Известные узоры",mode=DisplayMode.markdown),
                                DisplayLookup(field="Обсуждение_Творчества", title="Обсуждение творчества",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_1", title="Фотография 1",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_2", title="Фотография 2",mode=DisplayMode.markdown),
                                ],), ],)
@app.get("/api/mnolosloy/hudozhniky",response_model=FastUI,response_model_exclude_none=True)
async def otris_hudozhnik():
    return components.Div(class_name="fs-6 text-center",
                        components=
                          [components.Heading(text="Данные художников", level=1),
                            components.Table(data=data_hudozhniky, columns=[
                                DisplayLookup(field="Имя", title="Имя",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фамилия", title="Фамилия",mode=DisplayMode.markdown),
                                DisplayLookup(field="Дата_Рождения", title="Дата_Рождения"),
                                DisplayLookup(field="Возраст_Лет", title="Возраст_Лет"),
                                DisplayLookup(field="Дата_Памяти", title="Дата_Памяти"),
                                DisplayLookup(field="Годовщина_Лет",title="Годовщина_Лет"),
                                DisplayLookup(field="Известные_Узоры", title="Известные_Узоры",mode=DisplayMode.markdown),
                                DisplayLookup(field="Обсуждение_Творчества", title="Обсуждение_Творчества",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_1", title="Фотография_1",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_2", title="Фотография_2",mode=DisplayMode.markdown),
                                ],), ],)
@app.get("/api/gamajun/hudozhniki/zlata",response_model=FastUI,response_model_exclude_none=True)
async def otris_ZlatY():
    return components.Div(class_name="fs-2 text-center",
                        components=
                          [components.Heading(text="Название и изображения платков кисти Златы Александровны Ольшевской", level=1),
                            components.Table(data=data_uzory_12, columns=[
                                DisplayLookup(field="Название_Узора", title=""),
                                DisplayLookup(field="Название_Узора_2", title=""),
                                DisplayLookup(field="Название_Узора_3", title=""),
                                DisplayLookup(field="Название_Узора_4", title=""),
                                ],), ],)
@app.get("/api/gamajun/hudozhniki/{id_hudozhika}",response_model=FastUI,response_model_exclude_none=True)
async def otris_uzorov(id_hudozhika: int):
    for hudozhnik in Hudozhniky:
        if hudozhnik[8]== id_hudozhika:
            return components.Div(class_name="fs-2 text-center",
                        components=
                          [components.Heading(text=f"Название и изображения платков кисти {hudozhnik[9]}", level=1),
                            components.Table(data=grupi_uzory[id_hudozhika], columns=[
                                DisplayLookup(field="Название_Узора", title=""),
                                DisplayLookup(field="Название_Узора_2", title=""),
                                DisplayLookup(field="Название_Узора_3", title=""),
                                DisplayLookup(field="Название_Узора_4", title=""),
                                ],), ],)
    return components.Div(class_name="fs-2 text-center",
                          components=[components.Heading(text="Художник не найден", level=1),
                                      components.Link(components=[components.Text(text="К ТАБЛИЦЕ ХУДОЖНИКОВ")],
                                    on_click=GoToEvent(url="https://pulherija-c47cb3169d8b.herokuapp.com/gamajun/hudozhniki"))])
from templates import nazv_symbolov,opis_symboli,traktovka_kolority
@app.middleware("http")
async def visitor_metrics(request:Request,call_next):
    #получаю IP пользователя
    сlient_ip=request.client.host if request.client else None
    resource_path=str(request.url)
    resource_path_splitted=resource_path.split("/")
    vremja=datetime.now(tallinn_tz)
    response = await call_next(request)
    vremja_2=datetime.now(tallinn_tz)
    status_code = response.status_code
    oper_time = vremja_2 - vremja
    if "static" in resource_path_splitted:
        return response
    elif "root" in resource_path_splitted:
        return response
    elif "127.0.0.1" in resource_path_splitted:
        return response
    elif "api" not in resource_path_splitted:
        return response
    # вывод тяжёлой задачи в фон
    else:
        message = f"время посещения -> {vremja}; ip пользователя -> {сlient_ip}; адрес ресурса -> {resource_path}; статус -> {status_code}; время исполнения ->{oper_time}"
        await registr_visit(message)
        await DB_registr_visit(message)
        return response
from fastapi.responses import HTMLResponse
import bcrypt
from sqlalchemy import select
from datamodels import Users, Seanss
import uuid
from fastapi import Query,Request, Form
from typing import Annotated
from raw_html import wrong_password, autorize_page
from fastapi.templating import Jinja2Templates
from email_validator import validate_email, EmailNotValidError
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
templates = Jinja2Templates(directory="templates")
configuracija_pochty = ConnectionConfig(MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
                                            MAIL_FROM=os.getenv("MAIL_FROM"),
                                            MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
                                            MAIL_FROM_NAME=os.getenv("MAIL_FROM_NAME"),
                                            MAIL_PORT=os.getenv("MAIL_PORT"), MAIL_SERVER=os.getenv("MAIL_SERVER"),
                                            MAIL_STARTTLS=os.getenv("MAIL_STARTTLS"),
                                            MAIL_SSL_TLS=os.getenv("MAIL_SSL_TLS"),
                                            USE_CREDENTIALS=os.getenv("USE_CREDENTIALS"),
                                            VALIDATE_CERTS=True)
async def polzak_vstavka(polzak_predstavlenije:list,polzak_soobzhenije:str,polzak_proverka:list):
    session = session_factory()
    async with session:
            try:
                polzovatel_eksemprjar=Users(Никнейм=polzak_predstavlenije[0],АватарФото="static/krasna-devica.jpg",
                                АдресПочты=polzak_predstavlenije[2],СсылкаТелеграмм=polzak_predstavlenije[3],
                                ОтпечатокПароля=polzak_predstavlenije[1],Должность="Пользователь",Разрешение="Предварительный"
                                )
                session.add(polzovatel_eksemprjar)
                await session.commit()
                await session.close()
                try:
                    async with broker:
                        await broker.publish(message="ПУЛЬХЕРИЯ СООБЩАЕТ: ДОБАВЛЕН НОВЫЙ ПОЛЬЗОВАТЕЛЬ", queue="PLATOKY")
                        await broker.publish(message=f"{polzak_soobzhenije}", queue="PLATOKY")
                except:
                    print("БРОКЕР НЕИСПРАВЕН")
            except:
                async with broker:
                    await broker.publish(message="ОШИБКА БД ПРИ РЕГИСТРАЦИИ ПОЛЬЗОВАТЕЛЯ", queue="PLATOKY")
                    await session.rollback()
                    await session.close()
    session = session_factory()
    async with session:
        try:
            predvarit_polzovatel_eksempjar=Users_Confirmator(Никнейм=polzak_proverka[0],
            АдресПочты=polzak_proverka[1],Конфирматор=polzak_proverka[2],Запрошено_раз=0,
            Дата_запроса=datetime.now(tallinn_tz).strftime("%Y-%m-%d"),Число_Ошибок=0)
            session = session_factory()
            session.add(predvarit_polzovatel_eksempjar)
            await session.commit()
            await session.close()
            try:
                async with broker:
                    await broker.publish(message=f"ПУЛЬХЕРИЯ СООБЩАЕТ: ПОЛЬЗОВАТЕЛЬ НА ОДОБРЕНИИ ПОЧТЫ", queue="PLATOKY")
                    await broker.publish(message=f"{polzak_proverka}", queue="PLATOKY")
            except:
                print("БРОКЕР НЕИСПРАВЕН")
        except:
            async with broker:
                await broker.publish(message="ПУЛЬХЕРИЯ СООБЩАЕТ: ОШИБКА БД ПРИ РЕГИСТРАЦИИ ПОЛЬЗОВАТЕЛЯ", queue="PLATOKY")
                await session.rollback()
                await session.close()
async def pismo_confirmator(subject: str, recipients: str, body: str):
    recipient_list = []
    recipient_list.append(recipients)
    message = MessageSchema(subject=subject, recipients=recipient_list, body=body, subtype=MessageType.plain)
    fast_mail = FastMail(configuracija_pochty)
    await fast_mail.send_message(message)
async def pismo_privetstvije(subject: str, recipients: str, body: str):
    recipient_list = []
    recipient_list.append(recipients)
    message = MessageSchema(subject=subject, recipients=recipient_list, body=body, subtype=MessageType.plain)
    fast_mail = FastMail(configuracija_pochty)
    await fast_mail.send_message(message)
@app.get("/mnogosloy-register", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_mnogosloy_register(request: Request):
    return templates.TemplateResponse(request=request,name="registration_form.html")
@app.get("/dashboard", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_dashboard(request: Request):
    Username="Феврония"
    return templates.TemplateResponse(request=request,name="dashboard.html",context={"Username": Username})
@app.get("/login", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_mnogosloy_register(request: Request):
    return templates.TemplateResponse(request=request,name="login_page.html")
@app.post("/register-validation", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_register_validation(background_task: BackgroundTasks,request: Request,Username: str=Form(),Password:str=Form(),Password_2:str=Form(),Email:str=Form(),Telegram_link:str=Form(),Antibot:int=Form()):
    if Antibot  not in [23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]:
        return templates.TemplateResponse(request=request, name="registration_result.html",
        context={"platoky_adress": platoky_adress})
    elif Password != Password_2:
        return templates.TemplateResponse(request=request, name="registration_result.html",
        context = {"Username": Username, "Password": Password, "Password_2": Password_2, "Email": Email,
                   "Telegram_link": Telegram_link, "Failure": "NotMatch","platoky_adress": platoky_adress})
    elif not (any(symbol.isdigit() for symbol in Password)) or not (any(symbol.isalpha() for symbol in Password)):
        return templates.TemplateResponse(request=request, name="registration_result.html",
                                          context={"Username": Username, "Password": Password, "Password_2": Password_2,
                                                   "Email": Email,
                                                   "Telegram_link": Telegram_link, "Failure": "PasswordCompositsion","platoky_adress": platoky_adress})
    try:
        validate_email(Email,check_deliverability=False)
        pass
    except EmailNotValidError:
        return templates.TemplateResponse(request=request, name="registration_result.html",
                                          context={"Username": Username, "Password": Password, "Password_2": Password_2,
                                                   "Email": Email,
                                                   "Telegram_link": Telegram_link, "Failure": "InvalidEmail","platoky_adress": platoky_adress})
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    # создание интерфейса для sql запроса
    cursor = connection.cursor()
    zapros = "SELECT АдресПочты FROM Пользователи WHERE АдресПочты=%s"
    # отправить запрос системе управления
    cursor.execute(zapros, (Email,))
    row=cursor.fetchone()
    if row:
        cursor.close()
        connection.close()
        return templates.TemplateResponse(request=request, name="registration_result.html",
                                          context={"Username": Username, "Password": Password, "Password_2": Password_2,
                                                   "Email": Email,
                                                   "Telegram_link": Telegram_link, "Failure": "Emailisused"})
    zapros= "SELECT Никнейм FROM Пользователи WHERE Никнейм=%s"
    cursor.execute(zapros, (Username,))
    row = cursor.fetchone()
    if row:
        cursor.close()
        connection.close()
        return templates.TemplateResponse(request=request, name="registration_result.html",
                                          context={"Username": Username, "Password": Password, "Password_2": Password_2,
                                                   "Email": Email,
                                                   "Telegram_link": Telegram_link, "Failure": "Usernameisused","platoky_adress": platoky_adress})
    cursor.close()
    connection.close()
    import bcrypt
    import uuid
    password_bytes=Password.encode("utf-8")
    otpechatok=bcrypt.hashpw(password_bytes,bcrypt.gensalt(rounds=12))
    row_flash=str(otpechatok)
    hash=row_flash[2:-1]
    confirmator = str(uuid.uuid4())
    polzak_predstavlenije=[Username,hash,Email,Telegram_link]
    polzak_proverka = [Username,Email,confirmator]
    polzak_soobzhenije="Имя пользователя"+"->"+ Username +"; "+"Адрес почты"+"->"+ Email + "; "+ "Телеграм"+"->"+Telegram_link
    background_task.add_task(polzak_vstavka,polzak_predstavlenije,polzak_soobzhenije,polzak_proverka)
    subject="Подвердите адрес почты!"
    recipients=Email
    body0=f"Дорогой,{Username}! Добро пожаловать в Платочную вселенную!"
    body1 =f"Для завершения регистрации введите код потверждения\n\n{confirmator}\n\nв соотвестсвующую графу на Платочном сайте"
    body=body0+body1
    background_task.add_task(pismo_confirmator,subject,recipients,body)
    return templates.TemplateResponse(request=request,name="registration_confirm.html",context={"platoky_adress": platoky_adress,"Email":Email})
@app.post("/final-check", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_final_check(background_task: BackgroundTasks, Email: Annotated[str,Query()],request: Request,ConfirmationCode:str=Form()):
    print(Email,ConfirmationCode)
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    cursor = connection.cursor()
    zapros = "SELECT Конфирматор from Пользователи_Предварительный WHERE АдресПочты=%s"
    cursor.execute(zapros, (Email,))
    row = cursor.fetchone()
    if row:
        kod_s_bazy=row[0]
        if kod_s_bazy == ConfirmationCode:
                zapros = "SELECT Никнейм from Пользователи_Предварительный WHERE АдресПочты=%s"
                cursor.execute(zapros, (Email,))
                row = cursor.fetchone()
                Username = row[0]
                zapros="DELETE FROM Пользователи_Предварительный WHERE Никнейм=%s"
                cursor.execute(zapros,(Username,))
                zapros= "UPDATE Пользователи SET Разрешение='Активен' WHERE Никнейм=%s"
                cursor.execute(zapros, (Username,))
                connection.commit()
                cursor.close()
                connection.close()
                subject = "Добро пожаловать в платочную вселенную!"
                recipients = Email
                body0 = f"Дорогой,{Username}! Добро пожаловать в Платочную вселенную!"
                body1 ="""Регистрация успешно завершена! Теперь Вам доступны такие уникальные ресурсы проекта как Конструктор многослойных нарядов, платочный
                микроблог и учебные пособия по Павловопосадским платкам"""
                body = body0 + body1
                background_task.add_task(pismo_privetstvije,subject, recipients, body)
                return templates.TemplateResponse(request=request,name="registration_finished.html",context={"platoky_adress": platoky_adress,"Username": Username})
        else:
            cursor.close()
            connection.close()
@app.get("/finished", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_finish_registration(request: Request):
    Username="Секлетея"
    return templates.TemplateResponse(request=request, name="registration_finished.html",
                                      context={"platoky_adress": platoky_adress, "Username": Username})
@app.get("/email-confirmation", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_mnogosloy_main(request: Request):
    return templates.TemplateResponse(request=request,name="registration_confirm.html")
@app.get("/mnogosloy-mainmain", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def otris_mnogosloy_main(request: Request):
    return templates.TemplateResponse(request=request,name="mnogosloy-mainmain.html")
@app.post("/adminkamain", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def adminka_main(request: Request,username: Annotated[str,Query()],x_custom_header: Annotated[str,Query()]):
    return templates.TemplateResponse(request=request,name="adminka_main.html")
@app.get("/mnogosloy-main", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def mnogosloy_main(request: Request):
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    # создание интерфейса для sql запроса
    cursor = connection.cursor()
    zapros = "UPDATE Набор_красной_многослойности SET Номер_Красного_Пальто = 1, Номеркраcныхсапог = 1, Номер_Красного_Платка = 1 WHERE id=1"
    # отправить запрос системе управления
    cursor.execute(zapros)
    connection.commit()
    zapros = """SELECT Адрес_Красного_Пальто from Адрес_изображения_красного_пальто WHERE id=1"""
    cursor.execute(zapros)
    row = cursor.fetchone()
    adress_palto=row[0]
    zapros = """SELECT Адрес_Красных_Сапожек from Адрес_изображения_красных_сапожек WHERE id=1"""
    cursor.execute(zapros)
    row = cursor.fetchone()
    adress_sapozhek = row[0]
    zapros = """SELECT Адрес_Красных_Платков from Адрес_изображения_красного_платка WHERE id=1"""
    cursor.execute(zapros)
    row = cursor.fetchone()
    adress_platok = row[0]
    cursor.close()
    connection.close()
    return templates.TemplateResponse(request=request,name="mnogosloy-main.html",context={"adress_palto": adress_palto,"adress_sapozhek":adress_sapozhek,"adress_platok":adress_platok})
@app.get("/mnogosloy-red-change", summary="mnogosloy",tags=["mnogosloy"],response_class=HTMLResponse)
async def mnogosloy_red_change(request: Request,object_to_change: Annotated[str,Query()]):
    if object_to_change == "palto":
        import psycopg2 as ps
        connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
        # создание интерфейса для sql запроса
        cursor = connection.cursor()
        zapros = "SELECT Номер_Красного_Пальто, Номеркраcныхсапог, Номер_Красного_Платка FROM Набор_красной_многослойности WHERE id=1"
        # отправить запрос системе управления
        cursor.execute(zapros)
        row = cursor.fetchone()
        nomer_sapozhek= int(row[1])
        nomer_platka = int(row[2])
        nomer_palto = int(row[0])
        new_nomer_palto = nomer_palto + 1
        zapros = "SELECT Адрес_Красных_Сапожек FROM Адрес_изображения_красных_сапожек WHERE id=%s"
        cursor.execute(zapros,(nomer_sapozhek,))
        row = cursor.fetchone()
        adress_sapozhek = row[0]
        zapros = "SELECT Адрес_Красных_Платков FROM Адрес_изображения_красного_платка WHERE id=%s"
        cursor.execute(zapros, (nomer_platka,))
        row = cursor.fetchone()
        adress_platka = row[0]
        zapros = """SELECT Адрес_Красного_Пальто from Адрес_изображения_красного_пальто WHERE id=%s"""
        cursor.execute(zapros,(new_nomer_palto,))
        row = cursor.fetchone()
        if row:
            adress_palto = row[0]
            zapros = "UPDATE Набор_красной_многослойности SET Номер_Красного_Пальто=%s WHERE id=1"
            cursor.execute(zapros, (new_nomer_palto,))
            connection.commit()
            cursor.close()
            connection.close()
            return templates.TemplateResponse(request=request, name="mnogosloy-main.html",
                                      context={"adress_palto": adress_palto,"adress_platok":adress_platka,"adress_sapozhek":adress_sapozhek})
        else:
            zapros = "UPDATE Набор_красной_многослойности SET Номер_Красного_Пальто=1 WHERE id=1"
            cursor.execute(zapros)
            connection.commit()
            zapros = """SELECT Адрес_Красного_Пальто from Адрес_изображения_красного_пальто WHERE id=1"""
            cursor.execute(zapros)
            row = cursor.fetchone()
            adress_palto = row[0]
            cursor.close()
            connection.close()
            return templates.TemplateResponse(request=request, name="mnogosloy-main.html",
                                                  context={"adress_palto": adress_palto,"adress_platok":adress_platka,"adress_sapozhek":adress_sapozhek})
    elif object_to_change == "sapozhki":
        import psycopg2 as ps
        connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
        # создание интерфейса для sql запроса
        cursor = connection.cursor()
        zapros = "SELECT Номер_Красного_Пальто, Номеркраcныхсапог, Номер_Красного_Платка FROM Набор_красной_многослойности WHERE id=1"
        # отправить запрос системе управления
        cursor.execute(zapros)
        row = cursor.fetchone()
        nomer_palto = int(row[0])
        nomer_platka = int(row[2])
        nomer_sapozhek = int(row[1])
        new_nomer_sapozhek =  nomer_sapozhek + 1
        zapros = "SELECT Адрес_Красных_Платков FROM Адрес_изображения_красного_платка WHERE id=%s"
        cursor.execute(zapros, (nomer_platka,))
        row = cursor.fetchone()
        adress_platka = row[0]
        zapros = """SELECT Адрес_Красного_Пальто from Адрес_изображения_красного_пальто WHERE id=%s"""
        cursor.execute(zapros, (nomer_palto,))
        row = cursor.fetchone()
        adress_palto = row[0]
        zapros = """SELECT Адрес_Красных_Сапожек from Адрес_изображения_красных_сапожек WHERE id=%s"""
        cursor.execute(zapros,(new_nomer_sapozhek,))
        row = cursor.fetchone()
        if row:
            adress_sapozhek = row[0]
            zapros = "UPDATE Набор_красной_многослойности SET Номеркраcныхсапог=%s WHERE id=1"
            cursor.execute(zapros, (new_nomer_sapozhek,))
            connection.commit()
            cursor.close()
            connection.close()
            return templates.TemplateResponse(request=request, name="mnogosloy-main.html",
                                      context={"adress_palto": adress_palto,"adress_sapozhek": adress_sapozhek,"adress_platok": adress_platka})
        else:
            zapros = "UPDATE Набор_красной_многослойности SET Номеркраcныхсапог=1 WHERE id=1"
            cursor.execute(zapros)
            connection.commit()
            zapros = """SELECT Адрес_Красных_Сапожек from Адрес_изображения_красных_сапожек WHERE id=1"""
            cursor.execute(zapros)
            row = cursor.fetchone()
            adress_sapozhek = row[0]
            cursor.close()
            connection.close()
            return templates.TemplateResponse(request=request, name="mnogosloy-main.html",
                                                  context={"adress_palto": adress_palto,"adress_sapozhek": adress_sapozhek,"adress_platok": adress_platka})
    elif object_to_change == "platok":
        import psycopg2 as ps
        connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                                password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
        # создание интерфейса для sql запроса
        cursor = connection.cursor()
        zapros = "SELECT Номер_Красного_Пальто, Номеркраcныхсапог, Номер_Красного_Платка FROM Набор_красной_многослойности WHERE id=1"
        # отправить запрос системе управления
        cursor.execute(zapros)
        row = cursor.fetchone()
        nomer_sapozhek = int(row[1])
        nomer_palto = int(row[0])
        nomer_platka = int(row[2])
        new_nomer_platka = nomer_platka + 1
        zapros = "SELECT Адрес_Красных_Сапожек FROM Адрес_изображения_красных_сапожек WHERE id=%s"
        cursor.execute(zapros, (nomer_sapozhek,))
        row = cursor.fetchone()
        adress_sapozhek = row[0]
        zapros = """SELECT Адрес_Красного_Пальто from Адрес_изображения_красного_пальто WHERE id=%s"""
        cursor.execute(zapros, (nomer_palto ,))
        row = cursor.fetchone()
        adress_palto = row[0]
        zapros = "SELECT Адрес_Красных_Платков FROM Адрес_изображения_красного_платка WHERE id=%s"
        cursor.execute(zapros, (new_nomer_platka,))
        row = cursor.fetchone()
        if row:
            adress_platok = row[0]
            zapros = "UPDATE Набор_красной_многослойности SET Номер_Красного_Платка=%s WHERE id=1"
            cursor.execute(zapros, (new_nomer_platka,))
            connection.commit()
            cursor.close()
            connection.close()
            return templates.TemplateResponse(request=request, name="mnogosloy-main.html",
                                              context={"adress_palto": adress_palto, "adress_sapozhek": adress_sapozhek,
                                                       "adress_platok": adress_platok})
        else:
            zapros = "UPDATE Набор_красной_многослойности SET Номер_Красного_Платка=1 WHERE id=1"
            cursor.execute(zapros)
            connection.commit()
            zapros = """SELECT Адрес_Красных_Платков from Адрес_изображения_красного_платка WHERE id=1"""
            cursor.execute(zapros)
            row = cursor.fetchone()
            adress_platok = row[0]
            cursor.close()
            connection.close()
            return templates.TemplateResponse(request=request, name="mnogosloy-main.html",
                                              context={"adress_palto": adress_palto, "adress_sapozhek": adress_sapozhek,
                                                       "adress_platok": adress_platok})
            
            
        
@app.get("/admin", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def admin_panel_vhod():
    return autorize_page
from fastapi import File,UploadFile
from typing import List
import shutil
os.makedirs("static",exist_ok=True)
@app.get("/vstavka_publikacija", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def vstavka_publikacija(request: Request):
    return templates.TemplateResponse(request=request, name="mikroblog_form.html")
@app.post("/upload", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def vstavka_publikacija(request: Request,photo1:UploadFile=File(...),photo2:UploadFile=File(...),photo3:UploadFile=File(...),nazvanije1=Form(),nazvanije2=Form(),nazvanije3=Form()):
    nazvanija_foto = [nazvanije1, nazvanije2, nazvanije3]
    files=[photo1,photo2,photo3]
    saved_files=[]
    for i in range(3):
        file = files[i]
        nazvanije=nazvanija_foto[i]
        file_extension = os.path.splitext(file.filename)[1]
        new_filename = f"{nazvanije}{file_extension}"
        file_path=os.path.join("static",new_filename)
        with open(file_path,"wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        saved_files.append(new_filename)
    print(saved_files)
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
if __name__ == "__main__":
    #asyncio.run(photo())
    asyncio.run(main())
#except:
#peremycka=(" ")
#soobhenije=("Данные не прошли валидацию, ошибка в строке")
#return soobhenije + peremycka + str(i+1)
