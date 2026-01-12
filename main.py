import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, \
   KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup, \
   CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

class TopicState(StatesGroup):
   topic_name = State()

class TopicBase:
   questions: list[str]
   answer_variants: list[list[list[str]]]

   def __init__(self):
       self.points = 0
       self.stage = 0

   async def create_message(self, user_message: Message):
       buttons = [InlineKeyboardButton(text=var[0], callback_data=var[1]) for var in self.answer_variants[self.stage]]
       question_buttons = InlineKeyboardMarkup(
           inline_keyboard=[buttons]
       )
       await user_message.answer(
           f'Вопрос #{self.stage + 1}\n{self.questions[self.stage]}',
           reply_markup=question_buttons
       )

   async def check_answer(self, answer_type: str, user_message: Message):
       if answer_type == 'incor':
           await user_message.answer('Ответ не верный...')
       else:
           self.points += 1
           await user_message.answer('Ты молодец! +1')

       self.stage += 1

   def stop_game(self):
       if self.stage == len(self.questions):
           return True
       else:
           return False

class HistoryTopic(TopicBase):
   def __init__(self):
       super().__init__()
       self.questions = [
           'Кто такой Иван Грозный?',
           'В каком году закончилась ВОВ?',
           'Чья династия правила после Рюриковичей?'
       ]
       self.answer_variants = [
           [['Князь', 'incor'], ['Царь', 'cor'], ['Император', 'incor']],
           [['1913', 'incor'], ['988', 'incor'], ['1945', 'cor']],
           [['Романовы', 'cor'], ['Пушкины', 'incor'], ['Боголюбовы', 'incor']]
       ]

class MathTopic(TopicBase):
   def __init__(self):
       super().__init__()
       self.questions = [
           'Сколько будет 2 + 2?',
           'Как называется крыса, которая делит угол пополам?',
           'Скольки градусам равен один угол в равностороннем треугольнике?'
       ]
       self.answer_variants = [
           [['5', 'incor'], ['4', 'cor'], ['0', 'incor']],
           [['Математичка', 'incor'], ['Лариса', 'incor'], ['Биссектриса', 'cor']],
           [['60', 'cor'], ['45', 'incor'], ['30', 'incor']]
       ]

class ITTopic(TopicBase):
   def __init__(self):
       super().__init__()
       self.questions = [
           'Что такое поименованная ячейка памяти, хранящая информацию?',
           'Какие значения используются двоичной системе счисления?',
           'Выберите язык программирования'
       ]
       self.answer_variants = [
           [['Объект', 'incor'], ['Переменная', 'cor'], ['Функция', 'incor']],
           [['от 0 до F', 'incor'], ['от 0 до 9', 'incor'], ['от 0 до 1', 'cor']],
           [['Python', 'cor'], ['Blender', 'incor'], ['Roblox', 'incor']]
       ]

async def bot_answer(user_message: Message, user_state: FSMContext, topic_obj: TopicBase):
   if quiz.stop_game():
       await user_message.answer(f'Игра окончена! Твои баллы: {topic_obj.points}')
       await user_state.clear()
       await user_message.answer('Чтобы пройти другую викторину, вызови команду /start')
   else:
       await topic_obj.create_message(user_message)

TOKEN = '8542588962:AAF9RG6alL-P1Ky4ZUDuYDgBR3idFsBkXU8'
bot = Bot(token=TOKEN)
dp = Dispatcher()

buttons_text = ['История', 'Mатематика', 'Информатика']
kb_buttons = [KeyboardButton(text=topic) for topic in buttons_text]
kb = ReplyKeyboardMarkup(
   keyboard=[
       [kb_buttons[0], kb_buttons[1]],
       [kb_buttons[2]]
   ],
   input_field_placeholder='Выбери категорию...',
   resize_keyboard=True,
   one_time_keyboard=True
)

@dp.message(CommandStart())
async def command_start_handler(message: Message):
   await message.answer(
       f'Привет, {message.from_user.first_name}!\nВыбери категорию викторины',
       reply_markup=kb
   )

@dp.message(F.text.in_(buttons_text))
async def start_it_quiz(message: Message, state: FSMContext):
   await state.set_state(TopicState.topic_name)
   global quiz

   if message.text == buttons_text[0]:
       quiz = HistoryTopic()
   elif message.text == buttons_text[1]:
       quiz = MathTopic()
   else:
       quiz = ITTopic()

   await message.answer(f'Прекрасно! Начинаем викторину на тему {message.text}')
   await quiz.create_message(message)

@dp.callback_query(F.data.in_(['incor', 'cor']))
async def answer_query(callback: CallbackQuery, state: FSMContext):
   current_state = await state.get_state()
   if current_state == TopicState.topic_name.state:
       await quiz.check_answer(callback.data, callback.message)
       await bot_answer(callback.message, state, quiz)
   else:
       await callback.answer(
           text='Ты еще не выбрал тему викторины! Для этого вызови команду /start',
           show_alert=True
       )

async def main():
   await dp.start_polling(bot)

if __name__ == '__main__':
   asyncio.run(main())
