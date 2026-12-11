"""Ukrainian texts for tools/build_po.py, keyed by the English message.

Stock terms follow the Ukrainian translation of Odoo 18 itself
("Створити серійні/партійні номери", "Внутрішні посилання", "Надходження",
"Коригування залишків", "Брак", "Місцезнаходження джерела")."""

PLURAL_FORMS = (
    "nplurals=4; plural=(n % 1 == 0 && n % 10 == 1 && n % 100 != 11 ? 0 : n % 1 == 0 && "
    "n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? 1 : n % 1 == 0 && "
    "(n % 10 ==0 || (n % 10 >=5 && n % 10 <=9) || (n % 100 >=11 && n % 100 <=14 )) ? 2: 3);")

GEN = "«Створити серійні/партійні номери»"
ENABLE = "«Увімкнути керовану нумерацію»"
REMOVE = "«Вимкнути керовану нумерацію»"
CORRECT = "«Виправити серійний номер»"

TEXTS = {
    "%(name)s is not a valid number for %(product)s. Valid numbers look like %(sample)s. Type the number in this form.":
        "%(name)s — неправильний номер для товару %(product)s. Правильний номер має такий вигляд: %(sample)s. Введіть номер у такому вигляді.",
    "<b>Correct Serial</b> (on the serial number): renames a wrong number. A reason is required; the old name is never used again.":
        "<b>Виправити серійний номер</b> (на серійному номері): змінює помилковий номер. Причина обов'язкова; старий номер більше ніколи не видається.",
    "<b>Every unit needs a serial number.</b> A line has no number. Press <b>Generate Serials/Lots</b>, or pick an existing number.":
        "<b>Кожна одиниця потребує серійного номера.</b> У рядку нема номера. Натисніть <b>Створити серійні/партійні номери</b> або виберіть наявний номер.",
    "<b>One serial number is exactly one unit.</b> A line has a quantity above 1. Split it into lines of 1.":
        "<b>Один серійний номер — це рівно одна одиниця.</b> У рядку кількість більша за 1. Розділіть його на рядки по 1.",
    "<b>Only a Managed Serial Administrator can do this.</b> Ask the administrator.":
        "<b>Це може зробити лише адміністратор керованої нумерації.</b> Зверніться до адміністратора.",
    "<b>Remove from Management</b> (on the product): the emergency exit. A reason is required. The numbers of the product are no longer protected; the prefix and the counter stay reserved.":
        "<b>Вимкнути керовану нумерацію</b> (на товарі): аварійний вихід. Причина обов'язкова. Номери товару більше не захищені; префікс і лічильник лишаються закріпленими.",
    "<b>Serial Counters</b> (Inventory → Configuration): the prefix and the last number of every managed product.":
        "<b>Лічильники серійних номерів</b> (Склад → Налаштування): префікс і останній номер кожного товару з керованою нумерацією.",
    "<b>Share between Companies</b> (on an old serial number that belongs to one company): makes it one record for all companies.":
        "<b>Зробити спільним для всіх компаній</b> (на старому серійному номері, що належить одній компанії): робить його одним записом для всіх компаній.",
    "<b>The counter does not know the number.</b> Someone created this number around the checks. The administrator presses <b>Reconcile Counter</b>.":
        "<b>Лічильник не знає номера.</b> Хтось створив цей номер в обхід перевірок. Адміністратор натискає <b>Звірити лічильник</b>.",
    "<b>The counter reached the limit.</b> The product has used all numbers up to 99999. Ask the administrator.":
        "<b>Лічильник дійшов до межі.</b> Товар використав усі номери до 99999. Зверніться до адміністратора.",
    "<b>The counter would jump.</b> The counter would grow by more than 1000 numbers. If that is right, tick \"Confirm the jump\" and apply again.":
        "<b>Лічильник стрибнув би.</b> Лічильник зріс би більше ніж на 1000 номерів. Якщо так і має бути, поставте позначку «Підтвердити стрибок» і застосуйте ще раз.",
    "<b>The number does not exist for the product.</b> A new number was typed or scanned. Press <b>Generate Serials/Lots</b>, or pick a number that exists.":
        "<b>Номера для цього товару нема.</b> Введено або відскановано новий номер. Натисніть <b>Створити серійні/партійні номери</b> або виберіть наявний номер.",
    "<b>The number is already in use.</b> It is already in stock, maybe in another company. Ask the administrator.":
        "<b>Номер уже використовується.</b> Він уже є на складі, можливо, в іншій компанії. Зверніться до адміністратора.",
    "<b>The number is not in the source location.</b> In Odoo this number is somewhere else. Pick the number that is here. If the thing really is here, first move it here in Odoo with an internal transfer from where Odoo shows it.":
        "<b>Номера нема в місцезнаходженні джерела.</b> В Odoo цей номер в іншому місці. Виберіть номер, який є тут. Якщо річ справді тут, спершу перемістіть її в Odoo внутрішнім переміщенням з того місця, де її показує Odoo.",
    "<b>The number left stock in another way.</b> It was scrapped, counted out or used in manufacturing. Bring it back the same way: from the same scrap location, by a count, by unbuilding. Or ask the administrator.":
        "<b>Номер пішов зі складу іншим шляхом.</b> Його списали в брак, зняли коригуванням залишків або витратили у виробництві. Поверніть його тим самим шляхом: з того самого розташування браку, коригуванням залишків, розбиранням. Або зверніться до адміністратора.",
    "<b>The serial number cannot be edited, duplicated or deleted.</b> Issued numbers do not change. A real mistake: the administrator uses <b>Correct Serial</b>. An unused number: leave it.":
        "<b>Серійний номер не можна змінити, скопіювати чи видалити.</b> Видані номери не змінюються. Справжня помилка: адміністратор використовує <b>Виправити серійний номер</b>. Невикористаний номер: залиште його.",
    "A number is taken when you press the button. A cancelled receipt does not give it back; the next receipt continues with the next number.":
        "Номер займається в мить натискання. Скасоване надходження його не повертає; наступне надходження продовжує з наступного номера.",
    "A product cannot be created as managed. Create it first, then press \"Enable Managed Serial\".":
        "Товар не можна створити одразу з керованою нумерацією. Спершу створіть товар, потім натисніть " + ENABLE + ".",
    "A request key is required to issue serial numbers. Send a new unique key with each request.":
        "Для видачі серійних номерів потрібен ключ запиту. Надсилайте новий унікальний ключ з кожним запитом.",
    "A retired name cannot be changed: it stays withdrawn for good.":
        "Вилучений номер не можна змінити: він вилучений назавжди.",
    "A retired name cannot be deleted: it stays withdrawn for good.":
        "Вилучений номер не можна видалити: він вилучений назавжди.",
    "A serial counter cannot be deleted: its prefix and numbers stay reserved. To stop numbering, press \"Remove from Management\" on the product.":
        "Лічильник номерів не можна видалити: його префікс і номери лишаються закріпленими. Щоб зупинити нумерацію, натисніть " + REMOVE + " на товарі.",
    "A serial counter cannot be edited. Use \"Reconcile Counter\" on the product.":
        "Лічильник номерів не можна змінити вручну. Натисніть «Звірити лічильник» на товарі.",
    "A thing that already has a number (a return, a repair) comes back with that number: type or scan it, or pick it from the list.":
        "Річ, яка вже має номер (повернення, ремонт), повертається з цим номером: введіть або відскануйте його чи виберіть зі списку.",
    "Action": "Дія",
    "Administrator action that this dialog carries out.": "Дія адміністратора, яку виконує це вікно.",
    "An issue request cannot be changed: it records numbers that were already issued.":
        "Запит на видачу не можна змінити: у ньому записано вже видані номери.",
    "An issue request cannot be deleted: it records numbers that were already issued.":
        "Запит на видачу не можна видалити: у ньому записано вже видані номери.",
    "Another record with number %s exists for this product. Correct one of them first.":
        "Для цього товару є інший запис із номером %s. Спершу виправте один із них.",
    "Apply": "Застосувати",
    "Can enable Managed Serial on a product, remove it, reconcile the counter and correct serial numbers.":
        "Може вмикати й вимикати керовану нумерацію на товарі, звіряти лічильник і виправляти серійні номери.",
    "Cancel": "Скасувати",
    "Close": "Закрити",
    "Company": "Компанія",
    "Company of the operation that asked for the numbers.": "Компанія операції, яка запросила номери.",
    "Confirm the jump": "Підтвердити стрибок",
    "Correct Serial": "Виправити серійний номер",
    "Created by": "Створив",
    "Created on": "Створено",
    "Display Name": "Назва для відображення",
    "Document the numbers were issued for.": "Документ, для якого видано номери.",
    "Enable Managed Serial": "Увімкнути керовану нумерацію",
    "For a <b>managed</b> product Odoo gives every unit its own serial number <b>&lt;internal reference&gt;-NNN</b>, for example 700645-001, 700645-002. Nobody types or invents a new number. One number is one unit, in all companies together, for good.":
        "Для товару з <b>керованою нумерацією</b> Odoo дає кожній одиниці власний серійний номер <b>&lt;внутрішнє посилання&gt;-NNN</b>, наприклад 700645-001, 700645-002. Ніхто не вводить і не вигадує нового номера. Один номер — це одна одиниця, в усіх компаніях разом і назавжди.",
    "For the administrator": "Для адміністратора",
    "Get a number in a receipt": "Номер у надходженні",
    "Get a number in manufacturing": "Номер у виробництві",
    "How many numbers were asked for.": "Скільки номерів запрошено.",
    "ID": "ID",
    "Identifies what the numbers were issued for. The same key always returns the same numbers.":
        "Визначає, для чого видано номери. Той самий ключ завжди повертає ті самі номери.",
    "If Odoo lists numbers that a person must fix, rename them and press the button again.":
        "Якщо Odoo покаже номери, які має виправити людина, перейменуйте їх і натисніть кнопку ще раз.",
    "In the manufacturing order, press the button next to the Lot/Serial Number field that creates a new number. Odoo takes it from the same counter. Producing a batch gives each unit its own number the same way.":
        "У замовленні на виробництво натисніть кнопку біля поля «Партія/серійний номер», яка створює новий номер. Odoo бере його з того самого лічильника. Виготовлення партії так само дає кожній одиниці власний номер.",
    "Incoming line that brought this managed serial back into stock.":
        "Рядок надходження, яким цей керований номер повернувся на склад.",
    "Internal reference %(code)s is also used by another product (%(other)s). Make it unique first.":
        "Внутрішнє посилання %(code)s має також інший товар (%(other)s). Спершу зробіть його унікальним.",
    "Internal reference %s is reserved as the serial prefix of another product. Give this product another internal reference.":
        "Внутрішнє посилання %s закріплене як префікс номерів іншого товару. Дайте цьому товару інше внутрішнє посилання.",
    "Internal reference at the moment the product became managed. Reserved for this product for good.":
        "Внутрішнє посилання на мить увімкнення керованої нумерації. Закріплене за цим товаром назавжди.",
    "Internal reference of the product when it became managed. Every number starts with it.":
        "Внутрішнє посилання товару на мить увімкнення керованої нумерації. З нього починається кожен номер.",
    "Issue Request": "Запит на видачу",
    "Issue requests are recorded by Odoo only. Get numbers with \"Generate Serials/Lots\" in the operation.":
        "Запити на видачу записує лише Odoo. Номери отримуйте кнопкою " + GEN + " в операції.",
    "Key": "Ключ",
    "Labels printed ahead: press <b>Reconcile Counter</b> and raise the counter to the last printed number.":
        "Наклейки надруковано заздалегідь: натисніть <b>Звірити лічильник</b> і підніміть лічильник до останнього надрукованого номера.",
    "Last Issued Number": "Останній виданий номер",
    "Last Updated by": "Востаннє оновив",
    "Last Updated on": "Останнє оновлення",
    "Last number the counter gave out. It only grows.":
        "Останній номер, який видав лічильник. Він тільки зростає.",
    "Last number the counter gave out. The next serial number gets this number plus one.":
        "Останній номер, який видав лічильник. Наступний серійний номер отримає це число плюс один.",
    "Leave 0 to only re-read the existing numbers. Use a higher value when labels are already printed but not yet in Odoo.":
        "Залиште 0, щоб лише перечитати наявні номери. Введіть більше значення, якщо наклейки вже надруковано, а номерів в Odoo ще нема.",
    "Lot": "Партія",
    "Lot/Serial": "Партія/Серійний номер",
    "Made shared between companies by %(user)s (was %(company)s). Reason: %(reason)s.":
        "Зроблено спільним для всіх компаній: %(user)s (була компанія %(company)s). Причина: %(reason)s.",
    "Make a product managed (administrator)": "Увімкнення керованої нумерації (адміністратор)",
    "Make a receipt of the same quantity, press <b>Generate Serials/Lots</b>, put the labels on and validate.":
        "Створіть надходження на ту саму кількість, натисніть <b>Створити серійні/партійні номери</b>, наклейте наклейки й підтвердьте.",
    "Managed": "Керований",
    "Managed Number": "Керований номер",
    "Managed Product": "Товар із керованою нумерацією",
    "Managed Serial": "Керована нумерація",
    "Managed Serial Administrator": "Адміністратор керованої нумерації",
    "Managed Serial Counter": "Лічильник керованої нумерації",
    "Managed Serial Issue Request": "Запит на видачу керованих номерів",
    "Managed Serial Stock State": "Стан керованого номера",
    "Managed Serial enabled by %(user)s. Prefix %(prefix)s, counter starts at %(start)s.":
        "Керовану нумерацію увімкнув(-ла) %(user)s. Префікс %(prefix)s, лічильник починається з %(start)s.",
    "Managed Serial is switched with the buttons \"Enable Managed Serial\" and \"Remove from Management\" on the product, by the administrator.":
        "Керовану нумерацію вмикає й вимикає адміністратор кнопками " + ENABLE + " і " + REMOVE + " на товарі.",
    "Managed Serial: Administrator Action": "Керована нумерація: дія адміністратора",
    "Managed Serials: How It Works": "Керована нумерація: як це працює",
    "Managed serial number.": "Серійний номер із керованої нумерації.",
    "Name": "Назва",
    "Name taken away by a correction. It is never given out again.":
        "Номер, вилучений виправленням. Його більше ніколи не видадуть.",
    "Name the serial number gets. A managed number looks like '<internal reference>-NNN'; a name that was taken away by a correction cannot be used.":
        "Назва, яку отримає серійний номер. Керований номер має вигляд «<внутрішнє посилання>-NNN»; номер, вилучений виправленням, використати не можна.",
    "Needed when the counter rises by more than 1000 numbers. The counter never goes back.":
        "Потрібно, коли лічильник зростає більше ніж на 1000 номерів. Лічильник ніколи не повертається назад.",
    "New Serial Number": "Новий серійний номер",
    "Number %s was withdrawn by an earlier correction and cannot be used again. Choose another number.":
        "Номер %s вилучено попереднім виправленням, і його не можна використати знову. Виберіть інший номер.",
    "Odoo issues serial numbers '<internal reference>-NNN' for this product and accepts no other new number.":
        "Odoo сам видає серійні номери «<внутрішнє посилання>-NNN» для цього товару і не приймає інших нових номерів.",
    "Odoo issues the serial numbers of this product itself.":
        "Odoo сам видає серійні номери цього товару.",
    "Odoo starts issuing serial numbers '<internal reference>-NNN' for this product. Existing numbers of this form are adopted, other numbers stay as they are.":
        "Odoo починає сам видавати серійні номери «<внутрішнє посилання>-NNN» для цього товару. Наявні номери такого вигляду переходять під лічильник, решта лишається як є.",
    "Odoo will issue the serial numbers of this product itself and accept no other new number. Continue?":
        "Odoo сам видаватиме серійні номери цього товару і не прийматиме інших нових номерів. Продовжити?",
    "Off when the product was removed from management. The prefix and the counter stay reserved.":
        "Вимкнено, якщо для товару вимкнули керовану нумерацію. Префікс і лічильник лишаються закріпленими.",
    "On the product, set tracking to \"By Unique Serial Number\" and fill in an internal reference that no other product has.":
        "На товарі встановіть відстеження «За унікальним серійним номером» і заповніть внутрішнє посилання, якого нема в жодного іншого товару.",
    "Only a Managed Serial Administrator can do this. Ask your administrator.":
        "Це може зробити лише адміністратор керованої нумерації. Зверніться до адміністратора.",
    "Only members of the group \"Managed Serial Administrator\" see these buttons.":
        "Ці кнопки бачать лише учасники групи «Адміністратор керованої нумерації».",
    "Open the receipt and its detailed operations.":
        "Відкрийте надходження і його детальні операції.",
    "Ordinal": "Порядковий номер",
    "Origin": "Походження",
    "Place of the unit in its document: 1, 2, 3…": "Місце одиниці в документі: 1, 2, 3…",
    "Prefix": "Префікс",
    "Press <b>Enable Managed Serial</b>. Numbers that already look like &lt;internal reference&gt;-NNN are adopted; old and factory numbers stay and can still be picked.":
        "Натисніть <b>Увімкнути керовану нумерацію</b>. Номери, що вже мають вигляд &lt;внутрішнє посилання&gt;-NNN, переходять під лічильник; старі й заводські номери лишаються, їх і далі можна вибирати.",
    "Press <b>Generate Serials/Lots</b> and enter how many units. A first number typed there is ignored: Odoo gives the next numbers itself.":
        "Натисніть <b>Створити серійні/партійні номери</b> і введіть кількість одиниць. Перший номер, введений там, не враховується: Odoo сам дає наступні номери.",
    "Print the labels, put them on the things, validate the receipt.":
        "Надрукуйте наклейки, наклейте їх на речі, підтвердьте надходження.",
    "Product": "Товар",
    "Product %(product)s has serial numbers that a person must fix first:\n%(names)s\nCorrect them with \"Correct Serial\", then reconcile the counter again.":
        "Товар %(product)s має серійні номери, які спершу має виправити людина:\n%(names)s\nВиправте їх кнопкою " + CORRECT + ", потім звірте лічильник ще раз.",
    "Product %(product)s has serial numbers that a person must fix first:\n%(names)s\nRename them, then press \"Enable Managed Serial\" again.":
        "Товар %(product)s має серійні номери, які спершу має виправити людина:\n%(names)s\nПерейменуйте їх, потім знову натисніть " + ENABLE + ".",
    "Product %(product)s is managed and number %(name)s does not exist for it. Press \"Generate Serials/Lots\", the system will issue the number.":
        "Товар %(product)s має керовану нумерацію, і номера %(name)s для нього нема. Натисніть " + GEN + ", система сама видасть номер.",
    "Product %(product)s is managed and these numbers do not exist for it:\n%(names)s\nUse \"Generate Serials/Lots\", the system will issue the numbers.":
        "Товар %(product)s має керовану нумерацію, і цих номерів для нього нема:\n%(names)s\nНатисніть " + GEN + ", система сама видасть номери.",
    "Product %(product)s is managed: one serial number is exactly one unit. Number %(name)s has quantity %(qty)s. Split it into lines of 1.":
        "Товар %(product)s має керовану нумерацію: один серійний номер — це рівно одна одиниця. Номер %(name)s має кількість %(qty)s. Розділіть його на рядки по 1.",
    "Product %(product)s was managed with prefix %(prefix)s. Set its internal reference back to %(prefix)s first.":
        "Товар %(product)s мав керовану нумерацію з префіксом %(prefix)s. Спершу поверніть йому внутрішнє посилання %(prefix)s.",
    "Product %(product)s: number %(name)s already exists but the counter does not know it. No number was issued. Ask the administrator to reconcile the counter.":
        "Товар %(product)s: номер %(name)s уже є, але лічильник про нього не знає. Жодного номера не видано. Попросіть адміністратора звірити лічильник.",
    "Product %(product)s: the counter is at %(last)s and cannot be lowered. Enter a higher value, or 0 to only re-read the existing numbers.":
        "Товар %(product)s: лічильник має значення %(last)s, і зменшити його не можна. Введіть більше значення або 0, щоб лише перечитати наявні номери.",
    "Product %(product)s: the counter is at %(last)s and would jump to %(new)s. The counter never goes back; %(left)s numbers would be left. If this is right, tick \"Confirm the jump\" and apply again.":
        "Товар %(product)s: лічильник має значення %(last)s і стрибнув би до %(new)s. Лічильник ніколи не повертається назад; лишилося б %(left)s номерів. Якщо так і має бути, поставте позначку «Підтвердити стрибок» і застосуйте ще раз.",
    "Product %(product)s: the serial counter is at %(last)s and the limit is %(limit)s. No number was issued. Contact the administrator.":
        "Товар %(product)s: лічильник має значення %(last)s, а межа — %(limit)s. Жодного номера не видано. Зверніться до адміністратора.",
    "Product %s belongs to one company, so its serial numbers do too and cannot be shared.":
        "Товар %s належить одній компанії, тож і його серійні номери теж; зробити їх спільними не можна.",
    "Product %s has a reserved serial prefix and cannot be deleted. Archive it instead.":
        "Товар %s має закріплений префікс номерів, і його не можна видалити. Заархівуйте його.",
    "Product %s has no serial counter. Ask the administrator.":
        "Товар %s не має лічильника номерів. Зверніться до адміністратора.",
    "Product %s has no serial counter. Press \"Remove from Management\", then \"Enable Managed Serial\": the counter is rebuilt from the existing numbers.":
        "Товар %s не має лічильника номерів. Натисніть " + REMOVE + ", потім " + ENABLE + ": лічильник відновиться з наявних номерів.",
    "Product %s is already managed. Nothing to do.":
        "Товар %s уже має керовану нумерацію. Нічого робити не треба.",
    "Product %s is managed and has issued serial numbers: its company cannot be changed. Ask the administrator.":
        "Товар %s має керовану нумерацію і видані номери: його компанію змінити не можна. Зверніться до адміністратора.",
    "Product %s is managed: a serial number cannot be typed or imported. Press \"Generate Serials/Lots\" in the operation, the system will issue the number.":
        "Товар %s має керовану нумерацію: серійний номер не можна ввести чи імпортувати. Натисніть " + GEN + " в операції, система сама видасть номер.",
    "Product %s is managed: an existing serial number cannot be moved to it. Press \"Generate Serials/Lots\" in the operation to get a number for it.":
        "Товар %s має керовану нумерацію: наявний серійний номер не можна перенести на нього. Щоб отримати для нього номер, натисніть " + GEN + " в операції.",
    "Product %s is managed: create its serial numbers with \"Generate Serials/Lots\" in the operation.":
        "Товар %s має керовану нумерацію: його серійні номери створюйте кнопкою " + GEN + " в операції.",
    "Product %s is managed: every unit needs a serial number. Press \"Generate Serials/Lots\" or pick an existing number.":
        "Товар %s має керовану нумерацію: кожна одиниця потребує серійного номера. Натисніть " + GEN + " або виберіть наявний номер.",
    "Product %s is managed: its internal reference is the prefix of its serial numbers and cannot be changed. Ask the administrator.":
        "Товар %s має керовану нумерацію: його внутрішнє посилання — префікс серійних номерів, і змінити його не можна. Зверніться до адміністратора.",
    "Product %s is managed: its tracking cannot be changed. Ask the administrator.":
        "Товар %s має керовану нумерацію: його відстеження змінити не можна. Зверніться до адміністратора.",
    "Product %s is managed: the serial number of a done operation cannot be replaced. Ask the administrator to use \"Correct Serial\".":
        "Товар %s має керовану нумерацію: серійний номер у виконаній операції замінити не можна. Попросіть адміністратора скористатися " + CORRECT + ".",
    "Product %s is not managed. Nothing to remove.":
        "Товар %s не має керованої нумерації. Вимикати нічого.",
    "Product %s is not managed: Odoo does not issue numbers for it. Create its serial numbers as usual.":
        "Товар %s не має керованої нумерації: Odoo не видає для нього номерів. Створюйте його серійні номери як звичайно.",
    "Product %s is not managed: change the company of its serial number as usual.":
        "Товар %s не має керованої нумерації: компанію серійного номера змінюйте як звичайно.",
    "Product %s is not managed: edit the serial number as usual.":
        "Товар %s не має керованої нумерації: серійний номер змінюйте як звичайно.",
    "Product %s: fill in the internal reference, without spaces at the ends, first.":
        "Товар %s: спершу заповніть внутрішнє посилання, без пробілів на початку й у кінці.",
    "Product %s: set tracking to \"By Unique Serial Number\" first.":
        "Товар %s: спершу встановіть відстеження «За унікальним серійним номером».",
    "Product Moves (Stock Move Line)": "Переміщення товару (Рядок складського переміщення)",
    "Product Variant": "Варіант товару",
    "Product of the withdrawn name.": "Товар вилученого номера.",
    "Product or company not found. Check the IDs sent in the request.":
        "Товар або компанію не знайдено. Перевірте ідентифікатори в запиті.",
    "Product that this counter numbers.": "Товар, який нумерує цей лічильник.",
    "Product the action applies to.": "Товар, якого стосується дія.",
    "Product the numbers were issued for.": "Товар, для якого видано номери.",
    "Products without the \"Managed Serial\" flag work as before.":
        "Товари без позначки «Керована нумерація» працюють як раніше.",
    "Quantity": "Кількість",
    "Quants": "Залишки",
    "Raise Counter To": "Підняти лічильник до",
    "Re-read the existing numbers of this product, or raise the counter when labels were printed ahead.":
        "Перечитати наявні номери цього товару або підняти лічильник, якщо наклейки надруковано заздалегідь.",
    "Reason": "Причина",
    "Reason given for the correction.": "Причина, вказана при виправленні.",
    "Reconcile Counter": "Звірити лічильник",
    "Remove from Management": "Вимкнути керовану нумерацію",
    "Remove the company from this serial number, so that all companies use this one record.":
        "Прибрати компанію з цього серійного номера, щоб усі компанії користувалися цим одним записом.",
    "Removed from Managed Serial by %(user)s. Reason: %(reason)s. Prefix %(prefix)s and the counter stay reserved.":
        "Керовану нумерацію вимкнув(-ла) %(user)s. Причина: %(reason)s. Префікс %(prefix)s і лічильник лишаються закріпленими.",
    "Rename this serial number when it is really wrong. The old and the new name go to the history; the old name is never used again.":
        "Перейменувати цей серійний номер, якщо він справді помилковий. Старий і новий номер записуються в історію; старий номер більше ніколи не видається.",
    "Request that issued this number. Set by Odoo.": "Запит, яким видано цей номер. Ставить Odoo.",
    "Retired Managed Serial Name": "Вилучений керований номер",
    "Retired names are recorded by Odoo only. Use \"Correct Serial\" on the serial number.":
        "Вилучені номери записує лише Odoo. Скористайтеся " + CORRECT + " на серійному номері.",
    "Returned by": "Повернено рядком",
    "Serial Counters": "Лічильники серійних номерів",
    "Serial Numbers": "Серійні номери",
    "Serial Prefix": "Префікс номерів",
    "Serial Recount": "Переоблік без серійних номерів",
    "Serial counter reconciled by %(user)s: %(old)s → %(new)s.":
        "Лічильник номерів звірив(-ла) %(user)s: %(old)s → %(new)s.",
    "Serial counters are created by Odoo when a product becomes managed. Press \"Enable Managed Serial\" on the product.":
        "Лічильники номерів створює Odoo, коли на товарі вмикають керовану нумерацію. Натисніть " + ENABLE + " на товарі.",
    "Serial number %(name)s of %(product)s cannot be deleted: numbers of managed products stay for good. An unused number does no harm: leave it.":
        "Серійний номер %(name)s товару %(product)s не можна видалити: номери товарів із керованою нумерацією лишаються назавжди. Невикористаний номер не шкодить: залиште його.",
    "Serial number %(name)s of %(product)s cannot be duplicated. Press \"Generate Serials/Lots\" in the operation to get a new number.":
        "Серійний номер %(name)s товару %(product)s не можна скопіювати. Щоб отримати новий номер, натисніть " + GEN + " в операції.",
    "Serial number %(name)s of %(product)s cannot be edited. Ask the administrator to use \"Correct Serial\".":
        "Серійний номер %(name)s товару %(product)s не можна змінити. Попросіть адміністратора скористатися " + CORRECT + ".",
    "Serial number %(name)s of %(product)s is already in use: one number is one unit. Contact the administrator.":
        "Серійний номер %(name)s товару %(product)s уже використовується: один номер — одна одиниця. Зверніться до адміністратора.",
    "Serial number %(name)s of %(product)s is already in use: this receipt does not continue a confirmed move out. Contact the administrator.":
        "Серійний номер %(name)s товару %(product)s уже використовується: це надходження не продовжує підтвердженого виходу зі складу. Зверніться до адміністратора.",
    "Serial number %(name)s of %(product)s is not in the source location. Pick the number that is there, or receive this one first.":
        "Серійного номера %(name)s товару %(product)s нема в місцезнаходженні джерела. Виберіть номер, який там є, або спершу прийміть цей номер.",
    "Serial number %(name)s of %(product)s left stock in another way (scrap, count, manufacturing) and cannot be received like this. Bring it back the same way, or contact the administrator.":
        "Серійний номер %(name)s товару %(product)s пішов зі складу іншим шляхом (брак, коригування залишків, виробництво), і так прийняти його не можна. Поверніть його тим самим шляхом або зверніться до адміністратора.",
    "Serial number %s already exists for this product. Choose another number.":
        "Серійний номер %s для цього товару вже є. Виберіть інший номер.",
    "Serial number %s has open operations or reservations. Finish or cancel them first.":
        "Серійний номер %s має незавершені операції або резерви. Спершу завершіть або скасуйте їх.",
    "Serial number %s is already shared between companies. Nothing to do.":
        "Серійний номер %s уже спільний для всіх компаній. Нічого робити не треба.",
    "Serial number corrected by %(user)s: %(old)s → %(new)s. Reason: %(reason)s.":
        "Серійний номер виправив(-ла) %(user)s: %(old)s → %(new)s. Причина: %(reason)s.",
    "Serial number that carried this name before the correction.":
        "Серійний номер, який мав цю назву до виправлення.",
    "Serial number the action applies to.": "Серійний номер, якого стосується дія.",
    "Serial numbers issued for this request.": "Серійні номери, видані за цим запитом.",
    "Serial state rows are maintained by Odoo only. Move the unit with a stock operation.":
        "Стан номерів веде лише Odoo. Перемістіть одиницю складською операцією.",
    "Service number of a serial issued by Odoo for a managed product.":
        "Службове число серійного номера, виданого Odoo для товару з керованою нумерацією.",
    "Share between Companies": "Зробити спільним для всіх компаній",
    "Stock Move": "Складське переміщення",
    "Stop issuing numbers for this product. The prefix and the counter stay reserved; enabling again continues the numbering.":
        "Зупинити видачу номерів для цього товару. Префікс і лічильник лишаються закріпленими; після повторного ввімкнення нумерація продовжиться.",
    "That person counts these units down in Physical Inventory.":
        "Ця людина знімає ці одиниці в меню «Коригування залишків».",
    "The administrator gives one person the group \"Serial Recount\" for this time.":
        "Адміністратор на цей час дає одній людині групу «Переоблік без серійних номерів».",
    "The administrator takes the group away again.": "Потім адміністратор забирає цю групу.",
    "The counter cannot go above %s. Enter a smaller number.":
        "Лічильник не може перевищити %s. Введіть менше число.",
    "The managed number of a serial is set by Odoo only. Leave this field out of the request.":
        "Керований номер ставить лише Odoo. Не передавайте це поле в запиті.",
    "The new serial number is the same as the current one. Type another number, or cancel.":
        "Новий серійний номер такий самий, як чинний. Введіть інший номер або скасуйте.",
    "The number of Serial Numbers to generate must be greater than zero.":
        "Кількість серійних номерів для створення має бути більшою за нуль.",
    "The number of serial numbers to issue must be a whole number, 1 or more.":
        "Кількість серійних номерів для видачі має бути цілим числом, не меншим за 1.",
    "The serial counter is out of range.": "Лічильник номерів поза допустимими межами.",
    "Things in stock without a number": "Речі на складі без номера",
    "This internal reference is already reserved as a serial prefix of another product. Give this product another internal reference.":
        "Це внутрішнє посилання вже закріплене як префікс номерів іншого товару. Дайте цьому товару інше внутрішнє посилання.",
    "This name is already retired. Choose another number.":
        "Цей номер уже вилучено. Виберіть інший номер.",
    "This product already has a serial counter.": "Цей товар уже має лічильник номерів.",
    "This request was already processed. Open the operation again to see its serial numbers.":
        "Цей запит уже оброблено. Відкрийте операцію ще раз, щоб побачити її серійні номери.",
    "This request was already used for something else. Start the operation again.":
        "Цей запит уже використано для іншого. Почніть операцію знову.",
    "This serial number already has a state row.": "Цей серійний номер уже має запис стану.",
    "Transition only: can remove units of a managed product that have no serial number from an internal location to an inventory adjustment location. Empty by default; take it away from everyone when the transition is over.":
        "Лише на час переходу: може знімати одиниці товару з керованою нумерацією, які не мають серійного номера, з внутрішнього розташування на розташування коригування залишків. Типово порожня; після переходу заберіть її в усіх.",
    "Type the new serial number, without spaces at the ends.":
        "Введіть новий серійний номер, без пробілів на початку й у кінці.",
    "Units of a managed product that lie in stock without a serial number cannot be moved, delivered or scrapped. Give them numbers once:":
        "Одиниці товару з керованою нумерацією, які лежать на складі без серійного номера, не можна перемістити, доставити чи списати в брак. Дайте їм номери один раз:",
    "Units of this number in internal and transit locations of all companies together. At most 1.":
        "Одиниці цього номера у внутрішніх і транзитних розташуваннях усіх компаній разом. Щонайбільше 1.",
    "What it does": "Що це робить",
    "When Odoo refuses": "Коли Odoo відмовляє",
    "Why you do this. It is written to the history.":
        "Чому ви це робите. Запишеться в історію.",
    "Write the reason for removing the product from management.":
        "Напишіть причину вимкнення керованої нумерації.",
    "Write the reason for the change.": "Напишіть причину зміни.",
    "Write the reason for the correction.": "Напишіть причину виправлення.",
    "You have no access to company %s. Choose a company you work in, or ask the administrator for access.":
        "У вас нема доступу до компанії %s. Виберіть компанію, у якій працюєте, або попросіть доступ в адміністратора.",
    "Manufacturing Order": "Замовлення на виробництво",
    "Produce a batch of production order": "Виготовити партію виробничого замовлення",
}
