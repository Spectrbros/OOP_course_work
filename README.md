# Лабораторные работы по дисциплине «Объектно-ориентированное программирование»

## Содержание

1. [Работа 1 — Введение в ООП: классы, наследование, контейнеры](#work-1)
2. [Работа 2 — Интерфейсы классов, взаимодействие классов, перегрузка операций](#work-2)
3. [Работа 3 — Логическое разделение классов](#work-3)
4. [Работа 4 — Полиморфизм](#work-4)

---

<a id="work-1"></a>
## Работа 1 — Введение в ООП: классы, наследование, контейнеры

**Система:** управление складом и каталогом товаров.

- Иерархия товаров: `Product` → `Electronics` / `Clothing` / `Food` → конкретные товары
  (`Smartphone`, `Laptop`, `TShirt`, `Jacket`, `Milk`, `Bread`).
- Классы-атрибуты `Price`, `Quantity`, `Weight` с проверкой корректности значений.
- `Warehouse` — контейнер с ограничением вместимости; `WarehouseIterator` — обход товаров.
- Паттерны: **Фабричный метод / Абстрактная фабрика** (`ProductFactory` + 6 конкретных фабрик),
  **Итератор** (`WarehouseIterator`).
- Глубокое копирование (`copy` / `__deepcopy__`) и перемещение (`move_from`) склада.
- Поиск по ID / категории / цене, удаление по ID / индексу, перенос товара между складами.
- 5 демонстрационных сценариев.

### UML-диаграмма классов

```mermaid
classDiagram
    class Price {
        -value
        +value
    }
    class Quantity {
        -value
        +value
        +change(delta)
    }
    class Weight {
        -value
        +value
    }
    class Product {
        <<abstract>>
        -id
        -name
        -category
        -price
        -quantity
        -weight
        -warehouse
        +clone()*
        +change_quantity(delta)
        +set_price(price)
        +transfer_to(other)
        +info()
    }
    class Electronics {
        <<abstract>>
    }
    class Clothing {
        <<abstract>>
    }
    class Food {
        <<abstract>>
    }
    class Smartphone
    class Laptop
    class TShirt
    class Jacket
    class Milk
    class Bread
    class ProductFactory {
        <<abstract>>
        +create_product(name, price, quantity, weight)*
    }
    class SmartphoneFactory
    class LaptopFactory
    class TShirtFactory
    class JacketFactory
    class MilkFactory
    class BreadFactory
    class Warehouse {
        -products
        -max_size
        -current_size
        +size
        +max_size
        +products
        +copy()
        +copy_from(other)
        +move_from(other)
        +moved_from(other)$
        +add_product(product)
        +remove_by_id(id)
        +remove_by_index(index)
        +find_by_id(id)
        +find_by_category(category)
        +find_by_price(price)
    }
    class WarehouseIterator {
        -products
        -index
        +__iter__()
        +__next__()
    }

    Product *-- Price
    Product *-- Quantity
    Product *-- Weight
    Product --> Warehouse : located on

    Product <|-- Electronics
    Product <|-- Clothing
    Product <|-- Food
    Electronics <|-- Smartphone
    Electronics <|-- Laptop
    Clothing <|-- TShirt
    Clothing <|-- Jacket
    Food <|-- Milk
    Food <|-- Bread

    ProductFactory <|-- SmartphoneFactory
    ProductFactory <|-- LaptopFactory
    ProductFactory <|-- TShirtFactory
    ProductFactory <|-- JacketFactory
    ProductFactory <|-- MilkFactory
    ProductFactory <|-- BreadFactory

    SmartphoneFactory ..> Smartphone : creates
    LaptopFactory ..> Laptop : creates
    TShirtFactory ..> TShirt : creates
    JacketFactory ..> Jacket : creates
    MilkFactory ..> Milk : creates
    BreadFactory ..> Bread : creates

    Warehouse o-- "*" Product : contains
    Warehouse ..> WarehouseIterator : creates
    WarehouseIterator --> Product : iterates
```

**Модули:** `products.py`, `warehouse.py`, `product_factory.py`, `scenarios.py`, `main.py`.

---

<a id="work-2"></a>
## Работа 2 — Интерфейсы классов, взаимодействие классов, перегрузка операций

**Система:** управление заказами, способами доставки и акциями.

- `OrderManager` — создание заказов, отслеживание статусов, лимиты активных заказов,
  учёт оборота и количества клиентов.
- 3 способа доставки: `CourierDelivery`, `PickupDelivery`, `PostDelivery` — с расчётом
  стоимости, времени и проверкой доступности по весу и региону.
- 4 акции: `PercentDiscount`, `CashbackDiscount`, `FreeDeliveryDiscount`, `GiftDiscount`.
- Паттерны:
  - **Наблюдатель** — `IObserver` / `IObservable` / `OrderEvent`; `OrderManager` обновляет
    статистику при смене статуса заказа;
  - **Прокси** — `DeliveryProxy`: делегирование через `__getattr__`, проверка доступности,
    кеширование стоимости, автоматический fallback на альтернативную доставку;
  - **Стратегия** — интерфейсы `Discount` и `Delivery` с набором конкретных стратегий;
  - **Легковес** — `ProductType` с общим пулом и каталогом `ProductCategory`.
- Идиоматичные операции взаимодействия: `order + discount` (`__add__`), `order - product`
  (`__sub__`), `delivery << order` (`__lshift__`), вывод `str(order)`; для неподдерживаемых
  типов возвращается `NotImplemented`, деловые операции доступны и именованными методами.
- Явное клонирование изменяемого состояния: `Product.clone()` и `Order.clone()`
  (подписчики не копируются).
- Python-особенности: `abc.ABC` + `@abstractmethod`, snake_case, свойства `@property`
  вместо `get_*`, точка входа `main()` + `if __name__ == "__main__"`.
- Логирование всех операций с источниками `ORDER`, `DELIVERY`, `DISCOUNT`, `MANAGER`.
- 5 демонстрационных сценариев.

### UML-диаграмма классов

```mermaid
classDiagram
    class IObserver {
        <<interface>>
        +on_order_event(event)
    }
    class IObservable {
        <<interface>>
        +subscribe(observer)
        +unsubscribe(observer)
        +notify(event)
    }
    class OrderManager {
        -orders
        -customers
        -turnover
        -active_orders_count
        +create_order(customer, region, items)
        +update_status(order_id, status)
        +on_order_event(event)
        +turnover
        +active_orders_count
        +customer_count
    }
    class Order {
        -id
        -customer
        -region
        -items
        -status
        -delivery
        -discounts
        -total_price
        +__add__(discount)
        +__sub__(product)
        +__str__()
        +clone()
        +add_item(item)
        +remove_item(id)
        +set_status(status)
        +apply_discount(discount)
        +set_delivery(delivery)
        +total_weight
        +total_price
    }
    class Customer {
        -id
        -name
        -cashback_amount
        +add_cashback(amount)
    }
    class Product {
        -id
        -quantity
        -current_price
        -type
        +weight
        +total_price
        +change_quantity(delta)
    }
    class ProductType {
        -category
        -base_weight
        -base_price
        -pool$
        -catalog$
        +get_type(category)$
        +register_type(category, weight, price)$
    }
    class Delivery {
        <<abstract>>
        +name
        +get_cost(order)
        +get_estimated_time(order)
        +is_available(order)
        +__lshift__(order)
    }
    class CourierDelivery
    class PickupDelivery
    class PostDelivery
    class DeliveryProxy {
        -real_delivery
        -chosen_delivery
        -cost_cache
        -delivery_cache
        +__getattr__(attr)
        +get_cost(order)
        +get_estimated_time(order)
        +is_available(order)
        +choose_delivery(order)
    }
    class Discount {
        <<abstract>>
        +name
        +apply(order)
    }
    class PercentDiscount
    class CashbackDiscount
    class FreeDeliveryDiscount
    class GiftDiscount
    class OrderEvent {
        +order_id
        +old_status
        +new_status
        +timestamp
    }
    class Logger {
        +log(source, message)
        +records
    }
    class LoggingSource {
        <<enumeration>>
        ORDER
        DELIVERY
        DISCOUNT
        MANAGER
    }

    IObserver <|.. OrderManager
    IObservable <|.. Order
    OrderManager --> Order : observes
    Order --> Customer
    Order "1" o-- "*" Product
    Product --> ProductType : shared instance
    Order --> Delivery
    Order o-- Discount
    Delivery <|-- CourierDelivery
    Delivery <|-- PickupDelivery
    Delivery <|-- PostDelivery
    Delivery <|-- DeliveryProxy
    DeliveryProxy o-- Delivery : real + alternatives
    Discount <|-- PercentDiscount
    Discount <|-- CashbackDiscount
    Discount <|-- FreeDeliveryDiscount
    Discount <|-- GiftDiscount
    IObservable ..> OrderEvent
    IObserver ..> OrderEvent
    Logger --> LoggingSource
```

**Модули:** `manager/`, `order/`, `product/`, `delivery/`, `discount/`, `observer/`,
`customer/`, `logging/`, `scenarios.py`, `main.py`.

---

<a id="work-3"></a>
## Работа 3 — Логическое разделение классов

**Система:** единое приложение магазина и склада на базе работ №1–2.

- `WarehouseNetwork` хранит склады `main` и `secondary` и выполняет операции над нужным
  складом: поиск товара по ID, добавление, перенос, удаление, резервирование и списание.
- В `Warehouse` добавлены резервы: при создании заказа товар резервируется, при отправке
  резерв списывается из физического остатка, при отмене — освобождается. Доступное
  количество равно остатку минус резерв.
- Удаление, перенос и уменьшение остатка ниже резерва заблокированы. Если не хватает хотя
  бы одной позиции многопозиционного заказа, не резервируется ни одна позиция.
- `PaymentSystem` хранит баланс каждого клиента. Начальный баланс — `100000.00 RUB`.
  Поддерживаются пополнение, оплата и возврат при оплаченной отмене.
- `Order` фиксирует оплаченную сумму и стоимость доставки на момент оплаты. Изменение
  каталога после оплаты не меняет оплаченную сумму. При отмене оплаченного заказа деньги
  возвращаются, оборот уменьшается, кешбэк сторнируется.
- `ShopFacade` — единый вход для товаров, заказов, оплаты и просмотра данных. Фасад
  делегирует работу `WarehouseNetwork` или `ShopMediator`, но не дублирует расчёты.
- `ShopMediator` координирует создание заказа: проверка лимитов, резерв, создание `Order`,
  назначение доставки, применение скидки, проверка доступности и откат при ошибке.
  Отдельно обрабатываются оплата, отправка, подтверждение доставки и отмена.
- `Command` и `CommandResult` описывают действие пользователя и результат его выполнения.
  Реализовано 16 команд и 16 отдельных обработчиков.
- Цепочка обязанностей различает неизвестную команду и неверные аргументы известной
  команды. Ввод не выполняется через `eval`.
- `DeliveryService` создаёт прежние стратегии доставки и оборачивает их в `DeliveryProxy`.
  `DiscountService` создаёт нужную скидку по строке команды.
- Сохранены фабрики, итератор, Observer, `DeliveryProxy`, стратегии скидок и доставки,
  а также `ProductType`/`SharedData` (Flyweight).
- Паттерны:
  - **Фасад** — `ShopFacade` как единый вход;
  - **Посредник** — `ShopMediator`, координирующий склад, заказ, оплату, доставку и скидки;
  - **Команда** — `Command`/`CommandResult` и 16 конкретных команд;
  - **Цепочка обязанностей** — 16 обработчиков ввода;
  - старые паттерны (Factory, Iterator, Observer, Proxy, Strategy, Flyweight) продолжают
    использоваться в реальных сценариях.
- Запуск через `python main.py`: меню выбора режима, демонстрационные сценарии или
  интерактивный режим. В интерактивном режиме `exit` возвращает в меню.
- 3 демонстрационных сценария: работа №1, работа №2 и интеграция №3 с резервами,
  оплатой, отменой, возвратом и проверкой ошибок.

### UML-диаграмма классов

```mermaid
classDiagram
    class ShopFacade {
        +execute_command(line)
        +add_product(...)
        +change_price(...)
        +change_quantity(...)
        +move_product(...)
        +remove_product(...)
        +create_order(...)
        +confirm_payment(...)
        +ship_order(...)
        +cancel_order(...)
        +confirm_delivery(...)
        +top_up(...)
        +show_products(...)
        +show_orders(...)
        +show_statistics(...)
        +show_settings(...)
        +show_help()
    }
    class ShopMediator {
        +create_order(...)
        +confirm_payment(...)
        +ship_order(...)
        +cancel_order(...)
        +confirm_delivery(...)
        +top_up(...)
        +move_product(...)
        +remove_product(...)
        +get_statistics()
    }
    class WarehouseNetwork {
        +add_warehouse(...)
        +find_product(id)
        +add_product(...)
        +move_product(...)
        +remove_product(...)
        +reserve_many(...)
        +release_many(...)
        +write_off_many(...)
        +list_products(...)
        +summary()
    }
    class Warehouse {
        +reserve(...)
        +release(...)
        +write_off_reserved(...)
        +available_quantity(...)
        +reserved_quantity(...)
    }
    class OrderManager {
        +create_order(...)
        +confirm_payment(...)
        +ship_order(...)
        +cancel_order(...)
        +confirm_delivery(...)
        +rollback_creation(...)
        +active_orders_using_product(...)
        +get_statistics()
    }
    class Order {
        +add_item(...)
        +remove_item(...)
        +set_delivery(...)
        +apply_discount(...)
        +set_status(...)
        +paid_amount
        +total_price
        +reverse_cashback()
    }
    class OrderItem
    class PaymentSystem {
        +balance(customer)
        +top_up(customer, amount)
        +pay(customer, amount)
        +refund(customer, amount)
    }
    class DeliveryService {
        +create_delivery(type)
        +types()
    }
    class DeliveryProxy
    class DiscountService {
        +create(key)
        +names()
    }
    class Command {
        +execute()
        +run()
    }
    class CommandResult {
        +success
        +message
    }
    class Handler {
        +set_next(handler)
        +handle(tokens)
        +process(tokens)
    }

    ShopFacade --> Handler
    Handler --> Command
    Command --> ShopFacade
    Command ..> CommandResult
    ShopFacade --> ShopMediator
    ShopFacade --> WarehouseNetwork
    ShopMediator --> WarehouseNetwork
    ShopMediator --> OrderManager
    ShopMediator --> PaymentSystem
    ShopMediator --> DeliveryService
    ShopMediator --> DiscountService
    OrderManager --> Order
    Order --> OrderItem
    WarehouseNetwork --> Warehouse
    DeliveryService --> DeliveryProxy
```

### Команды

```text
add product <type> "<name>" <price> <quantity> <weight> [warehouse=<name>]
change price <productId> <newPrice>
change quantity <productId> <delta>
move product <productId> <warehouse>
remove product <productId>
show products [warehouse|all]

create order "<customer>" <age> <phone> <productId>:<quantity> ... <delivery> <region> [discount=<...>]
confirm payment <orderId>
ship order <orderId>
confirm delivery <orderId>
cancel order <orderId>
top up "<customer>" <amount>
show orders

show statistics
show settings
help
```

Цены — в рублях с копейками, вес — в килограммах, количество — в штуках.
Повторное добавление товара с теми же типом, именем, ценой и весом на тот же склад
отклоняется: в сообщении указывается ID существующего товара и команда `change quantity`.

**Модули:** `shop/`, `command/`, `handler/`, `warehouse/`, `payment/`, `order/`,
`manager/`, `product/`, `delivery/`, `discount/`, `observer/`, `customer/`,
`logging_service/`, `scenarios.py`, `main.py`.

---

<a id="work-4"></a>
## Работа 4 — Полиморфизм

**Система:** подсистема логирования для магазина из работ №1–3.

- `LogEvent` — одно событие лога: время, уровень (`INFO`, `WARNING`, `ERROR`, `ALERT`),
  источник (`USER`, `ORDER`, `PRICE`, `WAREHOUSE`, `ERROR`, `DELIVERY`, `DISCOUNT`) и сообщение.
- `ILogFormatter` и три форматтера — паттерн **Адаптер**:
  - `TextFormatter` — `[время] [уровень] [источник] сообщение`;
  - `JsonFormatter` — JSON-объект с полями `timestamp`, `level`, `source`, `message`;
  - `CsvFormatter` — строка `время;уровень;источник;сообщение` с заменой `;` и переводов строк.
- `ILogger` и три логгера — места вывода:
  - `ConsoleLogger` — консоль;
  - `FileLogger` — файл;
  - `NullLogger` — логирование отключено.
- `FileLogger` открывает файл в UTF-8, пишет с `flush`, закрывается через `close()`.
  Поддерживает контекстный менеджер `with`; в сценарии №4 используется `with FileLogger(...)`.
- `LoggingProxy` — паттерн **Прокси**: хранит текущий логгер и форматтер и меняет их на лету.
  При смене логгера старый закрывается. Событие форматируется один раз, поэтому вложенные
  прокси не создают дубли записей.
- `ErrorHandler` пишет ошибки с уровнем `ERROR` и источником `ERROR`.
- Логирование встроено в:
  - `ShopFacade` — команды пользователя, ошибки и остатки склада;
  - `OrderManager` — создание, оплату, отгрузку, доставку и отмену заказа;
  - `Warehouse` — приём, списание, перемещение, изменение количества и изменение цены;
  - `Order` — логгер для доставки и скидок;
  - `Delivery` / `DeliveryProxy` — сообщения доставки;
  - скидки — сообщения о применении скидок.
- Изменение цены пишется в виде:
  `price change: Laptop: 999.99 -> 850.00 (user: admin)`.
- `__str__` у `Product`, `Order`, `Warehouse` используется в логах.
- JSON-лог читается отдельной функцией `read_json_log`; десериализация не выполняется
  оператором ввода.
- Команды управления логированием обрабатываются цепочкой обязанностей:
  `set_logger console|file|null` и `set_format text|json|csv`.
  `show settings` показывает текущий логгер и формат.
- Старый `Logger` заменён новой подсистемой. `DeliveryProxy`, команды, склад, заказы,
  оплата, доставка и скидки из работ №1–3 сохранены.
- Меню: 1 — сценарии работ №1–3, 2 — сценарии работы №4, 3 — интерактивный режим.
- 4 демонстрационных сценария: консоль + текст, файл + JSON, ошибка + `NullLogger`,
  переключение CSV → текст на лету.

### UML-диаграмма классов

```mermaid
classDiagram
    class LogEvent {
        +timestamp
        +level
        +source
        +message
        +get_current_timestamp()$
        +now(level, source, message)$
    }
    class ILogFormatter {
        <<interface>>
        +format(event)
    }
    class TextFormatter
    class JsonFormatter
    class CsvFormatter
    class ILogger {
        <<interface>>
        +formatter
        +set_formatter(formatter)
        +format_data(data)
        +log(data)
        +close()
    }
    class ConsoleLogger
    class FileLogger {
        +filename
        +file
        +close()
        +__enter__()
        +__exit__(...)
    }
    class NullLogger
    class LoggingProxy {
        +current_logger
        +log(data)
        +set_logger(logger, filename)
        +set_formatter(formatter)
        +close()
    }
    class ErrorHandler {
        +report(error, source)
    }
    class ShopFacade
    class OrderManager
    class Warehouse
    class Order

    ILogFormatter <|.. TextFormatter
    ILogFormatter <|.. JsonFormatter
    ILogFormatter <|.. CsvFormatter
    ILogger <|-- ConsoleLogger
    ILogger <|-- FileLogger
    ILogger <|-- NullLogger
    ILogger <|-- LoggingProxy
    LoggingProxy --> ILogger : current logger
    LoggingProxy --> ILogFormatter : formatter
    LogEvent --> ILogFormatter : formatted by
    ErrorHandler --> ILogger
    ShopFacade --> LoggingProxy
    OrderManager --> LoggingProxy
    Warehouse --> LoggingProxy
    Order --> ILogger : delivery and discounts
```

### Команды

```text
set_logger console
set_logger file logs.json
set_logger null
set_format text
set_format json
set_format csv
show settings
```

Если для `set_logger file` не указать имя файла, используется `shop.log`.
Остальные команды магазина из работы №3 не изменились. Для просмотра склада
используется `show products main`; эта команда также пишет остатки в лог.

**Модули:** `logging_service/`, `shop/`, `manager/`, `warehouse/`, `order/`,
`delivery/`, `discount/`, `command/`, `handler/`, `product/`, `scenarios.py`, `main.py`.
