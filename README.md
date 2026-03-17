# Створення датасету

Код генерує реальні діалоги менеджера з клієнтом на українській мові.

## Структура датасету

Датасет ствоорюється на основі таких даних:

```
├─ INTENTS - Категорія звернення (Наприклад: payment_issue,refund_request,billing_question)
├─ SATISFACTIONS_LEVEL - На скільки клієнт задоволений розмовою (satisfied, neutral, unsatisfied)
├─ QUALITY_RANGE - Оцінка роботи менеджера (від 1 до 5)
```

Структура

```
└── dataset/
    ├── full.jsonl - Повний датсет зі всіма параметрами та діалогами
    ...
    ├── {INTENTS}_{SATISFACTIONS_LEVEL}_{QUALITY_RANGE}.jsonl - кожна варіація окремо
```

## Структура файлу датасету

```json
{
  "conversation_id": UUID,
  "intent": Категорія звернення,
  "customer_satisfaction": "satisfied|neutral|unsatisfied",
  "quality_score": від 1(Дуже погано) до 5(Ідеально),
  "contents": [
    {
      "speaker": "customer",
      "message": "Питання або відповідь клієнта",
      "agent_mistakes": null
    },
    {
      "speaker": "agent",
      "message": "Питання або відповідь менеджера",
      "agent_mistakes": [
          {
            "level": від 1(Маленька помилка) до 5(Дуже сильна помилка),
            "description": Опис помилки
          }
      ]
    }
  ]
}
```

## Алгоритм створення датасету

- Алгоритм створення датасету - графова струтура

- Створення всіх можливих комбінацій з використанням: INTENT, QUALITY_SCORE та CUSTOMER_SATISFACTION

- Створення Першого сповіщення клієнта за допомогою ШІ з наданим INTENT та CUSTOMER_SATISFACTION (надалі ROOT_MSG)

  Далі береться ROOT_MSG і створюється N можливих продовжень(надалі BRENCH_NUMBER) і додається в STACK

  До кожного в STACK застосовується той же алгоритм з додатковим елементом для ШІ - HISTORY (історія всіх реплік)

  Коли ШІ видає is_the_end=True або Кількість реплік перебільше число(надалі MAX_REPLICS) цей чат попадає в результат

- Записання результату в jsonl файл - {INTENTS}_{SATISFACTIONS_LEVEL}_{QUALITY_RANGE}.jsonl

- В кінці всі діалоги записуються в full.jsonl


## Візуалізація алгоритму

```

      |                                                                               |
Гілка 1 (intent="payment_issue" satisfaction="neutral")      Гілка 2 (intent="refund_request" satisfaction="satisfied")
              |                                                                       |
      Сповіщення клієнта (ROOT)                                            Сповіщення клієнта (ROOT)
              |                                                                       |
  |                               |                                        |                   |
Сповіщення менеджера  Сповіщення менеджера                      Сповіщення менеджера  Сповіщення менеджера
      |                          |                                         |                   |
  -----------               -----------                                -----------         КІНЕЦЬ ✅
  |         |               |         |                                |         |
Сповіщення  Сповіщення  Сповіщення  Сповіщення                  Сповіщення  Сповіщення
клієнта     клієнта     клієнта     клієнта                     клієнта     клієнта
  |         |           |         |                               |         |
КІНЕЦЬ ✅   КІНЕЦЬ ✅   КІНЕЦЬ ✅   КІНЕЦЬ ✅              КІНЕЦЬ ✅   КІНЕЦЬ ✅
```

## Результат

Ми створили датасет з 1971 Діалогами, 11490 Сповіщеннями, ~6 Сповіщень на один чат

Створення цього датасету зайняло 56 хвилин

Були використанні такі INTENTS - "payment_issue","refund_request","billing_question","subscription_cancel","plan_change"

## Чим ми відрізняємось

- Ми використовували LangChain - тому це універсальність (Ми використали Gemini а ви может використати вашу модельку яку ви важаєте правильної)

- Через графову струтуру з одними і тим же самими параметрами ми можемо згенеруватив в рази більше варіанів ніж простою генерацією

  Це як з Машиним навчанням для розпізнавання фотографій - хочеш кращу модель щоб справлялась в різних сутацій збільшуй датасет за допомогою розширення/зменшення фотографій, змінення ракурсу або повертання фотографій

  Тут точно так же з одним і тим же сповіщенням можна зробити максимально багато різних комбінацій продовження

- Всі парматери датасету можна змінювати Хочеш більше варіацій - змінюй BRENCH_NUMBER, хочеш більше реплік - змінюй MAX_REPLICS, хочеш більше тем для розмови - змінюй INTENTS

## Як запустити

Додай dataset_generator/config.py:

```py
GEMINI_API_KEY = ""

GEMINI_MODEL = "gemini-flash-lite-latest"


INTENTS = ["payment_issue","refund_request","billing_question","subscription_cancel","plan_change","pricing_question","trial_activation","account_access","account_security","profile_update","technical_error","feature_howto","feature_request","integration_setup","api_error","performance_issue","data_issue","notification_issue","order_status","return_exchange"]
SATISFACTIONS_LEVEL = ["satisfied", "neutral", "unsatisfied"]
QUALITY_RANGE = range(1, 6)

MIN_REPLICS, MAX_REPLICS = 3, 5
BRENCH_NUMBER = 2

from pathlib import Path
DATASET_DIR = Path("dataset")
```

### Запуск без Docker

Встановіть залежності:

```bash
pip install -r requirements.txt
```

Запусти код:

```bash
python3 dataset_generator/main.py
```

### Запуск з Docker

Запусти код:

```bash
docker-compose up dataset_generator
```

---

# Аналіз датасетів

Розбір діалогів за customer_satisfaction, quality_score та agent_mistakes

## Алгоритм створення датасету

- Обробка кожного чату

- за допомогою ШІ ідентифікуємо customer_satisfaction, quality_score та agent_mistakes

- В кінці всі результати записуються в response.json файл


## Структура response.json файлу

```json
{
  "conversation_id": UUID,
  "intent": Категорія звернення,
  "customer_satisfaction": "satisfied|neutral|unsatisfied",
  "quality_score": від 1(Дуже погано) до 5(Ідеально),
  "agent_mistakes": [
      {
      "level": від 1(Маленька помилка) до 5(Дуже сильна помилка),
      "description": Опис помилки
      }
  ]
}
```


## Наші переваги


- Все в асинхроні

  Тому якщо захочеться пришвидшити - це зробити буде легко

- Докер для легкого старту

- оброблення всіх можливих помилок і зрозуміле логування

- Легка для редагування струтура коду

## Як запустити

Додай data_analysis/config.py:

```py
GEMINI_API_KEY=""
GEMINI_MODEL = "gemini-flash-lite-latest"
```

### Запуск без Docker

Встановіть залежності:

```bash
pip install -r requirements.txt
```

Запусти код:

```bash
python3 data_analysis/main.py -d /data_analysis/dataset/full.jsonl
```

### Запуск з Docker

Запусти код:

```bash
docker-compose up data_analysis
```
