from fastapi.responses import HTMLResponse
import bcrypt
from sqlalchemy import select
from datamodels import Users, Seanss
import uuid
from fastapi import APIRouter
from fastapi import Query,Request, Form
from typing import Annotated
from raw_html import wrong_password, autorize_page
adminrouter = APIRouter()
from fastapi.templating import Jinja2Templates
templates = Jinja2Templates(directory="templates")
@adminrouter.post("/adminkamain", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def adminka_main(request: Request,username: Annotated[str,Query()],x_custom_header: Annotated[str,Query()]):
    return templates.TemplateResponse(request=request,name="adminka_main.html")
    return 0
@adminrouter.get("/admin", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def admin_panel_vhod():
    return autorize_page
@adminrouter.post("/wrong_password", summary="admin",tags=["admin"],response_class=HTMLResponse)
async def admin_panel_vhod():
    return wrong_password
@adminrouter.post("/authorize", summary="admin",tags=["admin"])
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
TablaMnogosloy(Cтолбец_Многослойность_1="Зимняя шапка,норка:\n\n!""[сапожки](static/mnogosloy-shapka-B.jpg)\n\nБрошь энтическая:\n\n!""[сапожки](static/mnogosloy-brosh-B.jpg)\n\nПояс:\n\n!""[сапожки](static/многослойность-пояс-зел.jpg)\n\nЗимняя обувь:\n\n!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_2="\n\nВерхний платок:\n\n!""[сапожки](static/mnogosloy-platok-zeleny-AAAA.jpg)\n\nНижний платок:\n\n!""[сапожки](static/mnogosloy-platok-zeleny-AAAA.jpg)\n\nШуба/пуховик:\n\n!""[сапожки](static/mnogosloy-puhan-zeleny-e.jpg)",Cтолбец_Многослойность_3="Верхнее платье/сарафан:\n\n!""[сапожки](static/mnogosloy-sarafan-2.jpg)\n\nНижнее платье:\n\n!""[сапожки](static/mnogosloy-platyje-2.jpg)",Cтолбец_Многослойность_4="Венец,ложный кокошник:\n\n!""[сапожки](static/mnogosloy-venec.jpg)\n\nКрепежные магнитики:\n\n!""[сапожки](static/mnogosloy-magnet.jpg)\n\nПоручи:\n\n!""[сапожки](static/mnogosloy-poruch.jpg)\n\nНабор колец:\n\n!""[сапожки](static/mnogosloy-kolca.jpg)\n\nПостолы:\n\n!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_5="Верхняя сорочка:\n\n!""[сапожки](static/mnogosloy-sorochka-B2.jpg)\n\nПоясок:\n\n!""[сапожки](static/mnogosloy-pojas-3.jpg)\n\nНижняя сорочка:\n\n!""[сапожки](static//mnogosloy-sorochka-A.jpg)",Cтолбец_Многослойность_6="!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_7="Верхний платок ->",Cтолбец_Многослойность_8="!""[сапожки](static/mnogosloy-plat-zelen-A.jpg)"),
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
@app.get("/api/gamajun/mikroblog",response_model=FastUI,response_model_exclude_none=True)
async def otris_mikroblog():
    elementy_bloga = []
    page_title = components.PageTitle(text="Платочный микроблог")
    elementy_bloga.append(page_title)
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
                                                   components.Paragraph(text=str(tekst_post))])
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
    #if "static" in resource_path_splitted:
        #else:
        #message=f"время посещения -> {vremja}; ip пользователя -> {сlient_ip}; адрес ресурса -> {resource_path}; статус -> {status_code}; время исполнения ->{oper_time}"
        #async with broker:
            #await broker.publish(message=f"{message}", queue="PLATOKY")
        #return response
#переадрессация для включения фронта
#@gamajun.get('/gamajun/{path:path}')
#async def gamajun_root() -> HTMLResponse:
    #return HTMLResponse(prebuilt_html(title='Твой путеводитель по Шалемании'))
#@gamajun.post('/gamajun/{path:path}')
#async def gamajun_root2() -> HTMLResponse:
    #return HTMLResponse(prebuilt_html(title='Твой путеводитель по Шалемании'))
#from fastapi.middleware.cors import CORSMiddleware
#gamajun.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
