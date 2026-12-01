
from pathlib import Path
from just_playback import Playback
import time
import keyboard
from tkinter import *
from tkinter import ttk
import threading
from PIL import Image, ImageTk, ImageOps
from mutagen.easyid3 import EasyID3
from mutagen.mp3 import MP3
import io

def namelist():             #список файлов вывод в консоль
    for n in mp3_files: 
        print(n.name)


first_load = True
def toggle():
    global number_track, my_pause, ignore_click
    ignore_click = True
    if not Player.active:
        Player.load_file(str(mp3_files[number_track]))
        load_metadata_tread()
        Player.play()
        play_button.config(image=tk_pause)
        my_pause = False
        update_ui_selection()
                 
    elif my_pause == True:
        Player.resume()
        play_button.config(image=tk_pause)
        my_pause = False
    else:
        Player.pause()
        play_button.config(image=tk_play)
        my_pause = True
    window.after(100, lambda *args: globals().update(ignore_click=False))

def down():
    global my_pause, number_track, sw
    number_track +=1
    if number_track > len(mp3_files) - 1:
        number_track = 0
    Player.stop()
    Player.load_file(str(mp3_files[number_track]))
    load_metadata_tread()
    Player.play()
    play_button.config(image=tk_pause)
    my_pause = False
    update_ui_selection()
    sw = True

def up():
    global my_pause, number_track
    number_track -=1
    if number_track < 0:
        number_track = len(mp3_files) - 1
    Player.stop()
    Player.load_file(str(mp3_files[number_track]))
    load_metadata_tread()
    Player.play()
    play_button.config(image=tk_pause)
    my_pause = False
    update_ui_selection()


def update_ui_selection():                                             #обновление подсветки трека
     global ignore_click
     ignore_click = True
     mp3_files_listbox.selection_clear(0, END)
     mp3_files_listbox.selection_set(number_track)
     mp3_files_listbox.see(number_track)
     window.after(100, lambda *args: globals().update(ignore_click=False))



def on_song_select(*args):                                                   #функция для прослушивания клика по листбоксу
    global number_track, old_index, Space_pause, my_pause, ignore_click
    if ignore_click:
             return
    old_index = number_track
    selected_index = mp3_files_listbox.curselection()
    if selected_index:
        new_index = selected_index[0]

        if new_index == number_track:
            if my_pause == True:
                 Player.resume()
                 play_button.config(image=tk_pause)
                 my_pause = False
                 return
            elif my_pause == False:
                 Player.pause()
                 play_button.config(image=tk_play)
                 my_pause = True
                 return
    
            
                    
        number_track = selected_index[0]
        Player.stop()
        Player.load_file(str(mp3_files[number_track]))
        load_metadata_tread()
        Player.play()
        play_button.config(image=tk_pause)


def control_buttons():                                                                     # ==взаимодействие с кнопками==
    global Down, Up, Space_past, number_track, ignore_click, my_pause
    while True:


        Space_now = keyboard.is_pressed('Space')                         #Space
        if Space_now and not Space_past:
           toggle()
        Space_past = Space_now
        
        
        
        Down_now = keyboard.is_pressed("Down")                          #down
        if Down_now and not Down:
            down()
        Down = Down_now


        Up_now = keyboard.is_pressed("Up")
        if Up_now and not Up:                                                  # Up
                up()
        Up = Up_now


        if keyboard.is_pressed('Esc'):                                          #Esc
            Player.stop()
            break
        time.sleep(0.05)



    


def load_metadata_tread():
    try:
        audio = EasyID3(mp3_files[number_track])
        local_title = audio.get('title', ['Неизвестно'])[0]
        ll = len(local_title)
        if ll > 17:
            if ll > 35:
                local_title = local_title[0:37] + "..."
            title.place(x=410, y=615)
            title2.place(x=410, y=644)
        else:
            if ll > 7:
                title.place(x=450, y=615)
                title2.place(x=450, y=644)
            else:
                title.place(x=500, y=615)
                title2.place(x=500, y=644)
        title.config(text=local_title)
    except:
        audio = 'Неизвестно'

    try:
        local_title2 = audio.get('artist', ['Неизвестно'])[0]
        if len(local_title2) > 40:
            local_title2 = local_title2[0:40] + "..."
        title2.config(text=local_title2)
    except:
        audio = 'Неизвестно'

    try:

        audio = MP3(mp3_files[number_track])
        if audio.tags:
            for tag in audio.tags.values():
                if tag.FrameID == 'APIC':
                    image_data = io.BytesIO(tag.data)
                    img = Image.open(image_data)
                    img = ImageOps.fit(img, (400, 400), Image.Resampling.LANCZOS)
                    tk_img =ImageTk.PhotoImage(img)
                    cover.config(image=tk_img)
                    cover.image = tk_img
                    break
    except Exception as e:
        print(f"Ошибка чтения обложки: {e}")





def update_pos_bar():
    if Player.active and not Player.paused:
        duraction = Player.duration
        curr_pos = Player.curr_pos
        if Player.active and not Player.paused:

            procent_pos = curr_pos/duraction
            x = procent_pos*1200

            bar.coords(linebar, 0, 10, x, 10)
    window.after(1500, update_pos_bar)

def update_bar_time():
    if Player.active and not Player.paused:
        duraction = Player.duration
        curr_pos = Player.curr_pos

        dur_song_min = (int(duraction) // 60)
        dur_song_sec = (int(duraction) % 60)

        cur_song_min = (int(curr_pos) // 60)
        cur_song_sec = (int(curr_pos) % 60)

        song_time.config(text= f"{cur_song_min}:{cur_song_sec:02}" + "/" + f"{dur_song_min}:{dur_song_sec:02}") #счет времени
    window.after(200, update_bar_time)


def update_track():
    global sw
    if Player.active and not Player.paused:
        duraction = Player.duration
        curr_pos = Player.curr_pos


        if duraction-curr_pos < 0.50:           #исправление бага отрисовки бара
            bar.coords(linebar, 0, 10, 1200, 10)

        

        
        if Player.active and not Player.paused and sw: #переключение трека
            try:
                if 0 < (duraction-curr_pos) < 1.2:
                    sw = False
                    window.after(3000, down)
            except:
                pass
    window.after(250, update_track)



def on_seek(event):
    bar.coords(linebar, 0, 10, event.x, 10)
    Player.seek((event.x/1200) * Player.duration)
def drag_barline(event):
    bar.coords(linebar, 0, 10, event.x, 10)
    Player.seek((event.x/1200) * Player.duration)

#------------------------------------------------------------------------------------------------


user = Path.home()   # индивидуальный путь
mpfoldread = user/'Music'   #итоговый путь

mp3_files = list(mpfoldread.rglob('*.mp3'))  #пути всех файлов

Player = Playback() #плеер


base_dir = Path(__file__).resolve().parent   #ауть к папке программы
img_path = base_dir/'icon'






window = Tk()                             #===окно===
window.geometry("1200x700")
window.title("wind mp3 player")
window.config(bg=("#0c1114"))

window.bind_class("Button", "<space>", lambda e: "break")


listbox_frame = Frame(window, bg="#0c1114")           #рамка листбокса
listbox_frame.place(x=30, y=170, height=400, width=500, anchor="nw")

mp3_files_listbox = Listbox(listbox_frame)                                #настройка листбокса
mp3_files_listbox.config(font=("Arial", 15),
                          bg=('#1c272e'), 
                         fg=("#fcfcfc"),
                         selectbackground=("#314552"),
                         height=10,
                         highlightthickness=0,
                         activestyle='none',
                         bd=0)
mp3_files_listbox.place(x=20, y=0, height=400, width=480, anchor="nw")





for track in mp3_files:
    audio = EasyID3(track)
    local_title = audio.get('title', ['Неизвестно'])[0]
    mp3_files_listbox.insert(END, local_title)               #===добавление треков===





scrollbar = Scrollbar(listbox_frame,                           #пролистка
                    orient="vertical", 
                    command = mp3_files_listbox.yview
                    )

scrollbar.pack(fill=Y, side=LEFT)
mp3_files_listbox.config(yscrollcommand=scrollbar.set)

frame_buttons_control = Frame(window, bg="#0c1114")       #рамка кнопок интерфейса
frame_buttons_control.place(x=820, y=600, width=400, height=140)


pil_play = Image.open(img_path/'play.png')                                                          #=======кнопки в интерфейсе========
pil_play = pil_play.resize((60, 60),  Image.Resampling.LANCZOS)                                     
tk_play = ImageTk.PhotoImage(pil_play)

pil_pause = Image.open(img_path/'pause.png')
pil_pause = pil_pause.resize((65, 65), Image.Resampling.LANCZOS)
tk_pause = ImageTk.PhotoImage(pil_pause)


play_button = Button(frame_buttons_control, command=toggle, takefocus=0,                    
                     bg="#0c1114",
                     bd=0,
                     activebackground="#0c1114",
                     activeforeground="white",
                     image=tk_play)                                    
play_button.place(x=200, y=10, width=60, height=60)



pil_up = Image.open(img_path/'up.png')
pil_up = pil_up.resize((40, 40),  Image.Resampling.LANCZOS)                                     
tk_up = ImageTk.PhotoImage(pil_up)
up_button = Button(frame_buttons_control,
                   command=up,
                   takefocus=0,
                   image=tk_up,
                   bg="#0c1114",
                   bd=0,
                   activebackground="#0c1114")
up_button.config(text="Up")
up_button.place(x=125, y=15, width=55, height=55)


pil_down = Image.open(img_path/'down.png')
pil_down = pil_down.resize((40, 40),  Image.Resampling.LANCZOS)                                     
tk_down = ImageTk.PhotoImage(pil_down)
down_button = Button(frame_buttons_control,
                   command=down,
                   takefocus=0,
                   image=tk_down,
                   bg="#0c1114",
                   bd=0,
                   activebackground="#0c1114")
down_button.config(text="Up")
down_button.place(x=285, y=15, width=55, height=55)                                                   
                                                                     #========метаданные в интерфейсе==========

cover = Label(bg="#0c1114")
cover.place(x=580, y=170)
pill_cover = Image.open(img_path/"dark_cover.png")
pill_cover = pill_cover.resize((400, 400), Image.Resampling.NEAREST)
tk_cover = ImageTk.PhotoImage(pill_cover)
cover.config(image=tk_cover)


title = Label(fg="#ffffff",             #имя песни
              bg="#0c1114",
              font=("Arial", 18)
              )
title.place(x=420, y=615)

title2 = Label(fg="#8a8a8a",           #автор
              bg="#0c1114",
              font=("Arial", 15)
              )
title2.place(x=420, y=644)

                                                                   #=======перемотка=======
bar = Canvas(bd=0,
               bg="#0c1114",
               borderwidth=0,
               highlightthickness=0
               )
bar.place(x=0, y=580, width=1200, height=20)


bar.create_line(0, 10, 1200, 10, fill="#8a8a8a", width=2)

linebar = bar.create_line(0, 10, 0, 10, fill="#ffffff", width=2)

song_time = Label(bg="#0c1114",
                  borderwidth=0,
                  text=" 0.00 / 0.00",
                  fg="#8a8a8a",
                  font=("Arilal", 13))
song_time.place(x=40,y =635)



sw = True
Space_past = False
Down = False
Up = False
is_paused = False
ignore_click = False
my_pause = False
number_track = 0

mp3_files_listbox.bind("<<ListboxSelect>>", on_song_select)                 #прослушивание клика по листбоксу
mp3_files_listbox.bind("<space>", lambda event: "break")                    #прослушивание пробела по листбоксу
bar.bind('<Button-1>', on_seek)
bar.bind('<B1-Motion>', drag_barline)



t = threading.Thread(target=control_buttons, daemon=True)
update_track()
update_pos_bar()
update_bar_time()
t.start()


window.mainloop()

