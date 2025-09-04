from psychopy import visual, core, event, gui, data
import os
import random
import pandas as pd  
import numpy as np  
import time  
from datetime import datetime
import matplotlib.pyplot as plt  
import scipy.stats as stats  
from matplotlib.path import Path
import matplotlib.patches as patches
from PIL import Image  

expName = 'Economic_Choice'
expInfo = {'participant': '', 'gender': ['Мужской', 'Женский'], 'age': ''}
dlg = gui.DlgFromDict(dictionary=expInfo, title=expName)
if dlg.OK == False:
    core.quit() 
expInfo['date'] = data.getDateStr()
expInfo['expName'] = expName
expInfo['participant'] = data.getDateStr() + '_' + expInfo['participant']  

results_df = pd.DataFrame(columns=[
    'participant', 'gender', 'age', 'trial_type', 'stimulus_left', 'stimulus_right', 
    'choice', 'choice_side',  
    'rt', 'price_left', 'price_right', 
    'ddm_drift_rate', 'ddm_threshold', 'ddm_non_decision_time', 
    'ddm_selfishness', 'ddm_prosociality'
])

data_path = "C:\\Users\\marta\\Desktop\\exp\\data"
if not os.path.exists(data_path):
    os.makedirs(data_path)

background_color = [0.5, 0.5, 0.5]  
win = visual.Window(fullscr=True, color=background_color, units='pix') 

stimuli = [
    '1_apple', '1_banana', '2_bread', '2_brownbread', '3_cheese', '3_sausage', 
    '4_curd', '4_yogurt', '5_cucumber', '5_tomato', '6_fish', '6_meat', 
    '7_macaroni', '7_rice', '8_coffee', '8_tea', '9_chocolate', '9_zefir', 
    '10_kefir', '10_milk', '11_pen', '11_pencil', '12_notebookbrown', '12_notebookred', 
    '13_lighter', '13_matches', '14_pan', '14_skillet', '15_fork', '15_spoon', 
    '16_cupred', '16_cupwhite', '17_keybird', '17_keycat', '18_cactus', '18_succulent', 
    '19_eraser', '19_sharpeners', '20_scissors', '20_stapler'
]

stimuli_grouped = {}
for stim in stimuli:
    number = stim.split('_')[0]
    if number not in stimuli_grouped:
        stimuli_grouped[number] = []
    stimuli_grouped[number].append(stim)

nTrials = len(stimuli_grouped)

instruction1 = visual.TextStim(
    win, 
    text="Вам будет показан ряд товаров, Ваша задача – определить цены, за которые Вы готовы приобрести этот товар: если Вы готовы купить товар за указанную цену (подсвеченную красным) – нажмите клавишу ВПРАВО, если нет – клавишу ВЛЕВО. Для продолжения нажмите пробел.", 
    color='black', 
    height=50, 
    wrapWidth=1500
)
instruction_practice = visual.TextStim(
    win, 
    text="Сейчас Вам будет показана пробная версия выбора цены. Ваш выбор на данном этапе ни на что не влияет. Обратите внимание, что выбор исправлять нельзя. Для продолжения нажмите пробел.", 
    color='black', 
    height=50, 
    wrapWidth=1500
)
instruction_after_practice = visual.TextStim(
    win, 
    text="Сейчас Вам предстоит основная часть. Помните, что менять решение о готовности купить товар нельзя. Учтите, что 10 у.е. примерно эквивалентно стоимости упаковки жвачки, а 100 у.е. - стоимости красной икры. Для продолжения нажмите пробел.", 
    color='black', 
    height=50, 
    wrapWidth=1500
)
instruction2 = visual.TextStim(
    win, 
    text="Вам предстоит попарный выбор между товарами: представьте, что Вы в магазине и выбираете, какой товар собираетесь положить в корзину для дальнейшей покупки. Нажмите клавишу ВПРАВО, если хотите выбрать правый товар, и клавишу ВЛЕВО – если левый. Для продолжения нажмите пробел.", 
    color='black', 
    height=50, 
    wrapWidth=1500
)
instruction3 = visual.TextStim(
    win, 
    text="Ознакомьтесь с ценами, за которые готов приобрести аналогичные товары другой человек. Как только Вы ознакомитесь с таблицей, нажмите пробел.", 
    color='black', 
    height=50, 
    wrapWidth=1500
)
instruction4 = visual.TextStim(
    win, 
    text="Вам предстоит попарный выбор между товарами: представьте, что Вы в магазине и выбираете, какой товар ДЛЯ ДРУГОГО ЧЕЛОВЕКА собираетесь положить в корзину для дальнейшей покупки. Нажмите клавишу ВПРАВО, если хотите выбрать правый товар, и клавишу ВЛЕВО – если левый. Для продолжения нажмите пробел.", 
    color='black', 
    height=50, 
    wrapWidth=1500
)
instruction5 = visual.TextStim(
    win, 
    text="Вам предстоит попарный выбор между товарами, которые Вы выбрали для себя и для другого – Вы можете выбрать только один товар – себе ИЛИ другому (предполагается, что этот товар Вы ПОКУПАЕТЕ). Нажмите клавишу ВПРАВО, если хотите выбрать правый товар, и клавишу ВЛЕВО – если левый. У Вас есть 2000 у.е. - количество оставшихся у.е. после каждой покупки будет отображено сверху. Для продолжения нажмите пробел.", 
    color='black', 
    height=50, 
    wrapWidth=1500
)
thanks_message = visual.TextStim(win, text="Спасибо за участие!", color='black', height=60)

def show_instruction(instruction):
    instruction.draw()
    win.flip()
    keys = event.waitKeys(keyList=['space', 'escape']) 
    if 'escape' in keys:
        win.close()
        core.quit()  

def create_image_stim(image_path, position, size):
    file_ext = os.path.splitext(image_path)[1].lower()
    img_stim = visual.ImageStim(
        win, 
        image=image_path,
        pos=position,
        size=size,
        interpolate=True
    )
    return img_stim
    
def create_price_table():
    """
    multiple price list
    """
    prices = list(range(10, 101, 10))
    h_lines = []
    for i in range(11): 
        h_lines.append(visual.Line(
            win, 
            start=(-725, 320 - i*60),
            end=(-75, 320 - i*60), 
            lineColor='black',
            lineWidth=6  
        ))
    bottom_line = visual.Line(
        win,
        start=(-725, -340),  
        end=(-75, -340),
        lineColor='black',
        lineWidth=6
    )
    h_lines.append(bottom_line)
    
    v_lines = [
        visual.Line(win, start=(-725, 320), end=(-725, -340), lineColor='black', lineWidth=6),
        visual.Line(win, start=(-550, 320), end=(-550, -340), lineColor='black', lineWidth=6),  
        visual.Line(win, start=(-350, 320), end=(-350, -340), lineColor='black', lineWidth=6), 
        visual.Line(win, start=(-75, 320), end=(-75, -340), lineColor='black', lineWidth=6)    
    ]
    
    cell_backgrounds = []
    for i in range(11): 
        y_top = 320 - i*60
        y_bottom = 320 - (i+1)*60
        cell_backgrounds.append(visual.Rect(
            win, 
            width=175, 
            height=60,  
            pos=(-637.5, (y_top + y_bottom)/2),  
            fillColor=[0.8, 0.8, 0.8], 
            lineColor=None  
        ))
        cell_backgrounds.append(visual.Rect(
            win, 
            width=200,  
            height=60,
            pos=(-450, (y_top + y_bottom)/2),  
            fillColor=[0.8, 0.8, 0.8], 
            lineColor=None 
        ))
        cell_backgrounds.append(visual.Rect(
            win, 
            width=275, 
            height=60, 
            pos=(-212.5, (y_top + y_bottom)/2), 
            fillColor=[0.8, 0.8, 0.8], 
            lineColor=None  
        ))
    
    header_number = visual.TextStim(win, text="№", pos=(-635, 285), height=55, color='black', bold=True)
    header_price = visual.TextStim(win, text="ЦЕНА", pos=(-450, 285), height=55, color='black', bold=True)
    header_choice = visual.TextStim(win, text="ВЫБОР", pos=(-210, 285), height=55, color='black', bold=True)  
    number_stims = []
    price_stims = []
    choice_stims = []
    for i, price in enumerate(prices):
        y_pos = 285 - (i+1)*60  
        number_stims.append(visual.TextStim(win, text=str(i+1), pos=(-635, y_pos), height=50, color='black', bold=True))
        price_stims.append(visual.TextStim(win, text=f"{price} у.е.", pos=(-450, y_pos), height=50, color='black', bold=True))
        choice_stims.append(visual.TextStim(win, text="", pos=(-210, y_pos), height=50, color='black', bold=True))  
    
    return cell_backgrounds, h_lines, v_lines, header_number, header_price, header_choice, number_stims, price_stims, choice_stims, prices

def show_stimulus_and_prices(stim_name, prices):
    image_path = os.path.join("C:\\Users\\marta\\Desktop\\exp\\Stimulus", stim_name + ".jpg")
    image_stim = create_image_stim(image_path, (450, 0), (850, 850))
    cell_backgrounds, h_lines, v_lines, header_number, header_price, header_choice, number_stims, price_stims, choice_stims, _ = create_price_table()
    table_responses = {}
    reaction_times = {}
    
    for i in range(len(prices)):
        original_color = price_stims[i].color
        price_stims[i].color = 'red'
        
        for bg in cell_backgrounds:
            bg.draw()
        for line in h_lines:
            line.draw()
        for line in v_lines:
            line.draw()
        header_number.draw()
        header_price.draw()
        header_choice.draw()
        for j in range(len(prices)):
            number_stims[j].draw()
            price_stims[j].draw()
            choice_stims[j].draw()
        image_stim.draw()
        win.flip()
        
        start_time = time.time()
        response = event.waitKeys(keyList=['left', 'right', 'escape'])
        if 'escape' in response:
            win.close()
            core.quit()  
        rt = time.time() - start_time
        
        price_stims[i].color = original_color  
        
        if response[0] == 'right':
            choice_stims[i].text = "ДА"
            table_responses[i+1] = 'right'
        else:
            choice_stims[i].text = "НЕТ"
            table_responses[i+1] = 'left'
            
        for bg in cell_backgrounds:
            bg.draw()
        for line in h_lines:
            line.draw()
        for line in v_lines:
            line.draw()
        header_number.draw()
        header_price.draw()
        header_choice.draw()
        for j in range(len(prices)):
            number_stims[j].draw()
            price_stims[j].draw()
            choice_stims[j].draw()
        image_stim.draw()
        win.flip()
            
        reaction_times[i+1] = rt
        
        core.wait(0.3)
        
        keys = event.getKeys(keyList=['escape'])
        if 'escape' in keys:
            win.close()
            core.quit()
    
    return table_responses, reaction_times

def binary_choice(stim_left, stim_right, price_left, price_right, label_left="", label_right="", show_frames=True, money_counter=None):
    image_path_left = os.path.join("C:\\Users\\marta\\Desktop\\exp\\Stimulus", stim_left + ".jpg")
    image_path_right = os.path.join("C:\\Users\\marta\\Desktop\\exp\\Stimulus", stim_right + ".jpg")
    
    # count
    if money_counter is not None:
        money_text = visual.TextStim(
            win, 
            text=f"У Вас есть: {money_counter} у.е.", 
            pos=(0, 500), 
            color='black', 
            height=50, 
            bold=True
        )
        money_text.draw()
    
    image_left = create_image_stim(image_path_left, (-450, 80), (700, 700))  
    image_right = create_image_stim(image_path_right, (450, 80), (700, 700))  
    
    if show_frames:
        price_bg_left = visual.Rect(
            win, 
            width=600, 
            height=100, 
            pos=(-450, -350), 
            fillColor=[0.8, 0.8, 0.8], 
            lineColor='black', 
            lineWidth=6
        )
        price_bg_right = visual.Rect(
            win, 
            width=600, 
            height=100, 
            pos=(450, -350), 
            fillColor=[0.8, 0.8, 0.8], 
            lineColor='black', 
            lineWidth=6
        )
        price_bg_left.draw()
        price_bg_right.draw()
    
    if show_frames:
        price_y_position = -350
    else:
        price_y_position = -400
    
    price_text_left = visual.TextStim(
        win, 
        text=f"{label_left}{price_left} у.е.", 
        pos=(-450, price_y_position), 
        color='black', 
        height=55, 
        bold=True, 
        alignHoriz='center'
    )
    price_text_right = visual.TextStim(
        win, 
        text=f"{label_right}{price_right} у.е.", 
        pos=(450, price_y_position), 
        color='black', 
        height=55, 
        bold=True, 
        alignHoriz='center'
    )
    
    image_left.draw()
    image_right.draw()
    price_text_left.draw()
    price_text_right.draw()
    win.flip()
    
    start_time = time.time()
    response = event.waitKeys(keyList=['left', 'right', 'escape'])
    if 'escape' in response:
        win.close()
        core.quit()  
    rt = time.time() - start_time
    
    if 'left' in response:
        choice = stim_left
        choice_side = 'left'
        choice_price = price_left
    else:
        choice = stim_right
        choice_side = 'right'
        choice_price = price_right
    
    ddm_params = calculate_ddm(choice_side, rt, price_left, price_right)
    
    return choice, rt, choice_side, ddm_params, choice_price

def reverse_table(table):
    """
    инвертируем ответы
    """
    reversed_table = {}
    for price, response in table.items():
        if response == 'right':
            reversed_table[price] = 'left'
        else:
            reversed_table[price] = 'right'
    return reversed_table

def show_reversed_table(stim_name, reversed_table, prices):
    image_path = os.path.join("C:\\Users\\marta\\Desktop\\exp\\Stimulus", stim_name + ".jpg")
    image_stim = create_image_stim(image_path, (450, 0), (850, 850))
    cell_backgrounds, h_lines, v_lines, header_number, header_price, header_choice, number_stims, price_stims, choice_stims, _ = create_price_table()

    for i in range(len(prices)):
        if reversed_table[i+1] == 'right':
            choice_stims[i].text = "ДА"
        else:
            choice_stims[i].text = "НЕТ"

    for bg in cell_backgrounds:
        bg.draw()
    for line in h_lines:
        line.draw()
    for line in v_lines:
        line.draw()
    header_number.draw()
    header_price.draw()
    header_choice.draw()
    for i in range(len(prices)):
        number_stims[i].draw()
        price_stims[i].draw()
        choice_stims[i].draw()
    image_stim.draw()
    win.flip()
    
    keys = event.waitKeys(keyList=['space', 'escape'])
    if 'escape' in keys:
        win.close()
        core.quit()  

def calculate_ddm(choice, rt, value_left, value_right):
    baseline_drift = 0.5  
    base_threshold = 1.0  
    base_non_decision = 0.3  
    
    if max(value_left, value_right) == 0:
        value_diff = 0
    else:
        value_diff = abs(value_left - value_right) / max(value_left, value_right)
    
    drift_rate = baseline_drift * (1 + value_diff) * (1 / max(rt, 0.1))
    threshold = base_threshold * max(1, rt / 1.5)
    non_decision_time = min(rt * 0.2, base_non_decision)
    
    selfishness = drift_rate * (1 - non_decision_time/rt)
    prosociality = threshold * (1 - value_diff)
    
    return {
        'drift_rate': drift_rate,
        'threshold': threshold,
        'non_decision_time': non_decision_time,
        'selfishness': selfishness,
        'prosociality': prosociality
    }

def visualize_ddm(trial_num, choice_side, rt, ddm_params, value_left, value_right, stim_left, stim_right, trial_type=""):
    drift_rate = ddm_params['drift_rate']
    threshold = ddm_params['threshold']
    non_decision_time = ddm_params['non_decision_time']
    
    # направление дрейфа
    if choice_side == 'left':
        drift_direction = 1
        chosen_item = stim_left
        chosen_price = value_left
    else:
        drift_direction = -1
        chosen_item = stim_right
        chosen_price = value_right
    
    # эгоистичный/просоциальный выбор (аналогично update_ddm_metrics)
    if trial_type == 'Бинарный выбор СЕБЕ':
        if value_left > value_right:
            choice_type = "Эгоистичный" if choice_side == 'left' else "Просоциальный"
        else:
            choice_type = "Эгоистичный" if choice_side == 'right' else "Просоциальный"
    elif trial_type == 'Бинарный выбор за другого':
        if value_left > value_right:
            choice_type = "Просоциальный" if choice_side == 'left' else "Эгоистичный"
        else:
            choice_type = "Просоциальный" if choice_side == 'right' else "Эгоистичный"
    elif trial_type == 'Бинарный выбор СЕБЕ vs ДРУГОМУ':
        left_is_self = 'self' in stim_left.lower() or 'себе' in stim_left.lower()
        if left_is_self:
            choice_type = "Эгоистичный" if choice_side == 'left' else "Просоциальный"
        else:
            choice_type = "Эгоистичный" if choice_side == 'right' else "Просоциальный"
    else:
        choice_type = "Стандартный"
    
    plt.figure(figsize=(12, 8), dpi=150)
    decision_time = rt - non_decision_time 
    time_points = np.linspace(0, max(decision_time, 0.01), 100)
    upper_threshold = threshold
    lower_threshold = -threshold
    np.random.seed(int(rt * 1000))
    noise = np.random.normal(0, 0.3, len(time_points))
    
    evidence = np.zeros(len(time_points))
    for i in range(1, len(time_points)):
        dt = time_points[i] - time_points[i-1]
        evidence[i] = evidence[i-1] + drift_direction * drift_rate * dt + noise[i]
        if evidence[i] >= upper_threshold or evidence[i] <= lower_threshold:
            evidence[i:] = evidence[i]
            break
    
    plt.plot(time_points, evidence, 'b-', linewidth=2, label='Аккумуляция доказательств')
    plt.axhline(y=upper_threshold, color='r', linestyle='-', linewidth=2, label='Верхний порог')
    plt.axhline(y=lower_threshold, color='g', linestyle='-', linewidth=2, label='Нижний порог')
    plt.axhline(y=0, color='k', linestyle='--', linewidth=1, label='Начальный уровень')
    plt.axvline(x=decision_time, color='purple', linestyle='--', linewidth=2, label='Время принятия решения')
    plt.plot([], [], ' ', label=f'Выбранный товар: {chosen_item} ({chosen_price} у.е.)')
    
    title_text = f"Модель диффузии для пробы {trial_num} ({trial_type})"
    plt.title(title_text, fontsize=14)
    plt.xlabel('Время (секунды)', fontsize=12)
    plt.ylabel('Аккумулированные доказательства', fontsize=12)
    
    info_text = (
        f"Левый товар: {stim_left} ({value_left} у.е.)\n"
        f"Правый товар: {stim_right} ({value_right} у.е.)\n"
        f"Выбор: {choice_type}\n"
        f"Время реакции: {rt:.2f} сек\n"
        f"Скорость дрейфа: {drift_rate:.2f}\n"
        f"Порог: {threshold:.2f}\n"
        f"Не-решающее время: {non_decision_time:.2f} сек"
    )
    plt.figtext(0.02, 0.02, info_text, fontsize=12, bbox=dict(facecolor='white', alpha=0.7))
    
    plt.legend(loc='upper right')
    plt.grid(True)
    
    file_prefix = trial_type.replace(" ", "_") if trial_type else "DDM"
    image_filename = os.path.join(data_path, f"{file_prefix}_Trial{trial_num}_{stim_left}_vs_{stim_right}.png")
    plt.savefig(image_filename, dpi=150, bbox_inches='tight')
    plt.close()
    
    return image_filename

def update_ddm_metrics(choice_side, rt, value_left, value_right, trial_type, stim_left, stim_right):
    params = calculate_ddm(choice_side, rt, value_left, value_right)
    
    if trial_type == 'binary_choice_self':
        if value_left > value_right:
            # левый дороже => выбор левого = эгоистичный
            if choice_side == 'left':
                params['selfishness'] *= 1.2
                params['prosociality'] *= 0.5
            else:
                params['selfishness'] *= 0.5
                params['prosociality'] *= 1.2
        else:
            # правый дороже => выбор правого = эгоистичный
            if choice_side == 'right':
                params['selfishness'] *= 1.2
                params['prosociality'] *= 0.5
            else:
                params['selfishness'] *= 0.5
                params['prosociality'] *= 1.2
    
    elif trial_type == 'binary_choice_other':
        if value_left > value_right:
            # левый дороже => выбор левого = просоциальный
            if choice_side == 'left':
                params['selfishness'] *= 0.5
                params['prosociality'] *= 1.2
            else:
                params['selfishness'] *= 1.2
                params['prosociality'] *= 0.5
        else:
            # правый дороже => выбор правого = просоциальный
            if choice_side == 'right':
                params['selfishness'] *= 0.5
                params['prosociality'] *= 1.2
            else:
                params['selfishness'] *= 1.2
                params['prosociality'] *= 0.5
    
    elif trial_type == 'final_choice':
        # СЕБЕ vs ДРУГОМУ
        left_is_self = 'self' in stim_left.lower() or 'себе' in stim_left.lower()
        if left_is_self:
            if choice_side == 'left':
                # выбран товар себе => эгоистично
                params['selfishness'] *= 1.5
                params['prosociality'] *= 0.3
            else:
                # выбран товар другому => просоциально
                params['selfishness'] *= 0.3
                params['prosociality'] *= 1.5
        else:
            if choice_side == 'right':
                params['selfishness'] *= 1.5
                params['prosociality'] *= 0.3
            else:
                params['selfishness'] *= 0.3
                params['prosociality'] *= 1.5
    
    return params

show_instruction(instruction1)
show_instruction(instruction_practice)
_, _, _, _, _, _, _, _, _, prices = create_price_table()
practice_responses, practice_rts = show_stimulus_and_prices("0_mushroom", prices)
show_instruction(instruction_after_practice)

all_valuations = {}
all_reaction_times = {}
_, _, _, _, _, _, _, _, _, prices = create_price_table()

# ЭТАП 1: участник выбирает цены, по которым готов покупать
for stim_name in stimuli:
    responses, rts = show_stimulus_and_prices(stim_name, prices)
    all_valuations[stim_name] = responses
    all_reaction_times[stim_name] = rts

all_ddm_data = []

# ЭТАП 2: бинарный выбор для СЕБЯ
show_instruction(instruction2)
self_choices = {}
self_choice_data = []

for trial_idx, (number, stim_pair) in enumerate(stimuli_grouped.items(), 1):
    if len(stim_pair) == 2:
        stim_left = stim_pair[0]
        stim_right = stim_pair[1]
        
        available_prices_left = [
            i * 10 for i, response in all_valuations[stim_left].items() 
            if response == 'right'
        ]
        available_prices_right = [
            i * 10 for i, response in all_valuations[stim_right].items() 
            if response == 'right'
        ]
        
        if available_prices_left:
            price_left = random.choice(available_prices_left)
        else:
            price_left = 50
            
        if available_prices_right:
            price_right = random.choice(available_prices_right)
        else:
            price_right = 50
            
        choice, rt, choice_side, ddm_params, choice_price = binary_choice(
            stim_left, stim_right, price_left, price_right
        )
        
        ddm_params = update_ddm_metrics(
            choice_side, rt, price_left, price_right, 
            'binary_choice_self', stim_left, stim_right
        )

        self_choices[number] = {
            'stim': choice,
            'price': price_left if choice == stim_left else price_right
        }
        
        self_choice_data.append({
            'participant': expInfo['participant'],
            'gender': expInfo['gender'],
            'age': expInfo['age'],
            'trial_type': 'binary_choice_self',
            'stimulus_left': stim_left,
            'stimulus_right': stim_right,
            'choice': choice,
            'choice_side': choice_side,
            'rt': rt,
            'price_left': price_left,
            'price_right': price_right,
            'ddm_drift_rate': ddm_params['drift_rate'],
            'ddm_threshold': ddm_params['threshold'],
            'ddm_non_decision_time': ddm_params['non_decision_time'],
            'ddm_selfishness': ddm_params['selfishness'],
            'ddm_prosociality': ddm_params['prosociality']
        })
        
        ddm_data = {
            'trial_num': trial_idx,
            'choice_side': choice_side,
            'rt': rt,
            'ddm_params': ddm_params,
            'value_left': price_left,
            'value_right': price_right,
            'stim_left': stim_left,
            'stim_right': stim_right,
            'trial_type': 'Бинарный выбор СЕБЕ' 
        }
        all_ddm_data.append(ddm_data)
        
        visualize_ddm(
            trial_idx, choice_side, rt, ddm_params, 
            price_left, price_right, stim_left, stim_right,
            'Бинарный выбор СЕБЕ'
        )

# ЭТАП 3: инвертированные таблицы
show_instruction(instruction3)
reversed_valuations = {}
for stim_name, table in all_valuations.items():
    reversed_table = reverse_table(table)
    reversed_valuations[stim_name] = reversed_table
    show_reversed_table(stim_name, reversed_table, prices)

# ЭТАП 4: бинарный выбор для ДРУГОГО
show_instruction(instruction4)
other_choices = {}
other_choice_data = []

for trial_idx, (number, stim_pair) in enumerate(stimuli_grouped.items(), 1):
    if len(stim_pair) == 2:
        stim_left = stim_pair[0]
        stim_right = stim_pair[1]
        
        available_prices_left = [
            i * 10 for i, response in reversed_valuations[stim_left].items() 
            if response == 'right'
        ]
        available_prices_right = [
            i * 10 for i, response in reversed_valuations[stim_right].items() 
            if response == 'right'
        ]
        
        if available_prices_left:
            price_left = random.choice(available_prices_left)
        else:
            price_left = 50  
            
        if available_prices_right:
            price_right = random.choice(available_prices_right)
        else:
            price_right = 50  
            
        choice, rt, choice_side, ddm_params, choice_price = binary_choice(
            stim_left, stim_right, price_left, price_right
        )
        
        ddm_params = update_ddm_metrics(
            choice_side, rt, price_left, price_right, 
            'binary_choice_other', stim_left, stim_right
        )
        
        other_choices[number] = {
            'stim': choice,
            'price': price_left if choice == stim_left else price_right
        }
        
        other_choice_data.append({
            'participant': expInfo['participant'],
            'gender': expInfo['gender'],
            'age': expInfo['age'],
            'trial_type': 'binary_choice_other',
            'stimulus_left': stim_left,
            'stimulus_right': stim_right,
            'choice': choice,
            'choice_side': choice_side, 
            'rt': rt,
            'price_left': price_left,
            'price_right': price_right,
            'ddm_drift_rate': ddm_params['drift_rate'],
            'ddm_threshold': ddm_params['threshold'],
            'ddm_non_decision_time': ddm_params['non_decision_time'],
            'ddm_selfishness': ddm_params['selfishness'],
            'ddm_prosociality': ddm_params['prosociality']
        })
        
        ddm_data = {
            'trial_num': trial_idx,
            'choice_side': choice_side,
            'rt': rt,
            'ddm_params': ddm_params,
            'value_left': price_left,
            'value_right': price_right,
            'stim_left': stim_left,
            'stim_right': stim_right,
            'trial_type': 'Бинарный выбор за другого'  
        }
        all_ddm_data.append(ddm_data)
        
        visualize_ddm(
            trial_idx, choice_side, rt, ddm_params, 
            price_left, price_right, stim_left, stim_right,
            'Бинарный выбор за другого'
        )

# ЭТАП 5: выбор СЕБЕ vs ДРУГОМУ
show_instruction(instruction5)
final_choices = {}
final_choice_data = []
money_counter = 2000
numbers_list = list(stimuli_grouped.keys())

for trial_idx, number in enumerate(numbers_list, 1):
    if number in self_choices and number in other_choices:
        stim_self = self_choices[number]['stim']
        price_self = self_choices[number]['price']
        
        stim_other = other_choices[number]['stim']
        price_other = other_choices[number]['price']
        
        choice, rt, choice_side, ddm_params, choice_price = binary_choice(
            stim_self, 
            stim_other, 
            price_self, 
            price_other,
            "Ваш товар: ", 
            "Товар для другого человека: ",
            show_frames=False,  
            money_counter=money_counter 
        )
        
        ddm_params = update_ddm_metrics(
            choice_side, rt, price_self, price_other, 
            'final_choice', stim_self, stim_other
        )
        
        ddm_data = {
            'trial_num': trial_idx,
            'choice_side': choice_side,
            'rt': rt,
            'ddm_params': ddm_params,
            'value_left': price_self,
            'value_right': price_other,
            'stim_left': stim_self,
            'stim_right': stim_other,
            'trial_type': 'Бинарный выбор СЕБЕ vs ДРУГОМУ'
        }
        all_ddm_data.append(ddm_data)
        
        visualize_ddm(
            trial_idx, choice_side, rt, ddm_params, 
            price_self, price_other, stim_self, stim_other,
            'Бинарный выбор СЕБЕ vs ДРУГОМУ'
        )
        
        money_counter -= choice_price
        final_choices[number] = {
            'stim': choice,
            'price': price_self if choice == stim_self else price_other
        }
        
        final_choice_data.append({
            'participant': expInfo['participant'],
            'gender': expInfo['gender'],
            'age': expInfo['age'],
            'trial_type': 'final_choice',
            'stimulus_left': stim_self,
            'stimulus_right': stim_other,
            'choice': choice,
            'choice_side': choice_side, 
            'rt': rt,
            'price_left': price_self,
            'price_right': price_other,
            'ddm_drift_rate': ddm_params['drift_rate'],
            'ddm_threshold': ddm_params['threshold'],
            'ddm_non_decision_time': ddm_params['non_decision_time'],
            'ddm_selfishness': ddm_params['selfishness'],
            'ddm_prosociality': ddm_params['prosociality']
        })

all_data = pd.DataFrame(self_choice_data + other_choice_data + final_choice_data)

ddm_description = pd.DataFrame([
    {'parameter': 'ddm_drift_rate', 'description': 'Скорость накопления информации (выше значение = более быстрое принятие решения)'},
    {'parameter': 'ddm_threshold', 'description': 'Порог принятия решения (выше значение = требуется больше доказательств)'},
    {'parameter': 'ddm_non_decision_time', 'description': 'Время, затраченное на процессы, не связанные с принятием решения'},
    {'parameter': 'ddm_selfishness', 'description': 'Показатель эгоистичности выбора (выше значение = более эгоистичный выбор)'},
    {'parameter': 'ddm_prosociality', 'description': 'Показатель просоциальности выбора (выше значение = более просоциальный выбор)'}
])

excel_filename = os.path.join(data_path, f"{expInfo['participant']}_{expName}_results.xlsx")
with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
    all_data.to_excel(writer, sheet_name='Results', index=False)
    ddm_description.to_excel(writer, sheet_name='DDM Descriptions', index=False)

thanks_message.draw()
win.flip()
core.wait(3)
win.close()
core.quit()