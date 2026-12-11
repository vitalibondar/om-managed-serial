"""Russian texts for tools/build_po.py, keyed by the English message.

Stock terms follow the Russian translation of Odoo 18 itself
("Сгенерировать серийные номера/партии", "Внутренняя ссылка", "Поступление",
"Физическая инвентаризация", "Брак", "Исходное местоположение")."""

PLURAL_FORMS = (
    "nplurals=4; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && "
    "(n%100<12 || n%100>14) ? 1 : n%10==0 || (n%10>=5 && n%10<=9) || "
    "(n%100>=11 && n%100<=14)? 2 : 3);")

GEN = "«Сгенерировать серийные номера/партии»"
ENABLE = "«Включить управляемую нумерацию»"
REMOVE = "«Отключить управляемую нумерацию»"
CORRECT = "«Исправить серийный номер»"

TEXTS = {
    "%(name)s is not a valid number for %(product)s. Valid numbers look like %(sample)s. Type the number in this form.":
        "%(name)s — неверный номер для товара %(product)s. Правильный номер выглядит так: %(sample)s. Введите номер в таком виде.",
    "<b>Correct Serial</b> (on the serial number): renames a wrong number. A reason is required; the old name is never used again.":
        "<b>Исправить серийный номер</b> (на серийном номере): меняет ошибочный номер. Причина обязательна; старый номер больше никогда не выдается.",
    "<b>Every unit needs a serial number.</b> A line has no number. Press <b>Generate Serials/Lots</b>, or pick an existing number.":
        "<b>Каждой единице нужен серийный номер.</b> В строке нет номера. Нажмите <b>Сгенерировать серийные номера/партии</b> или выберите существующий номер.",
    "<b>One serial number is exactly one unit.</b> A line has a quantity above 1. Split it into lines of 1.":
        "<b>Один серийный номер — ровно одна единица.</b> В строке количество больше 1. Разделите ее на строки по 1.",
    "<b>Only a Managed Serial Administrator can do this.</b> Ask the administrator.":
        "<b>Это может сделать только администратор управляемой нумерации.</b> Обратитесь к администратору.",
    "<b>Remove from Management</b> (on the product): the emergency exit. A reason is required. The numbers of the product are no longer protected; the prefix and the counter stay reserved.":
        "<b>Отключить управляемую нумерацию</b> (на товаре): аварийный выход. Причина обязательна. Номера товара больше не защищены; префикс и счетчик остаются закрепленными.",
    "<b>Serial Counters</b> (Inventory → Configuration): the prefix and the last number of every managed product.":
        "<b>Счетчики серийных номеров</b> (Склад → Конфигурация): префикс и последний номер каждого товара с управляемой нумерацией.",
    "<b>Share between Companies</b> (on an old serial number that belongs to one company): makes it one record for all companies.":
        "<b>Сделать общим для всех компаний</b> (на старом серийном номере, который принадлежит одной компании): делает его одной записью для всех компаний.",
    "<b>The counter does not know the number.</b> Someone created this number around the checks. The administrator presses <b>Reconcile Counter</b>.":
        "<b>Счетчик не знает номер.</b> Кто-то создал этот номер в обход проверок. Администратор нажимает <b>Сверить счетчик</b>.",
    "<b>The counter reached the limit.</b> The product has used all numbers up to 99999. Ask the administrator.":
        "<b>Счетчик дошел до предела.</b> Товар использовал все номера до 99999. Обратитесь к администратору.",
    "<b>The counter would jump.</b> The counter would grow by more than 1000 numbers. If that is right, tick \"Confirm the jump\" and apply again.":
        "<b>Счетчик скакнул бы.</b> Счетчик вырос бы больше чем на 1000 номеров. Если так и должно быть, отметьте «Подтвердить скачок» и примените еще раз.",
    "<b>The number does not exist for the product.</b> A new number was typed or scanned. Press <b>Generate Serials/Lots</b>, or pick a number that exists.":
        "<b>Такого номера у товара нет.</b> Введен или отсканирован новый номер. Нажмите <b>Сгенерировать серийные номера/партии</b> или выберите существующий номер.",
    "<b>The number is already in use.</b> It is already in stock, maybe in another company. Ask the administrator.":
        "<b>Номер уже используется.</b> Он уже есть на складе, возможно, в другой компании. Обратитесь к администратору.",
    "<b>The number is not in the source location.</b> In Odoo this number is somewhere else. Pick the number that is here. If the thing really is here, first move it here in Odoo with an internal transfer from where Odoo shows it.":
        "<b>Номера нет в исходном местоположении.</b> В Odoo этот номер в другом месте. Выберите номер, который есть здесь. Если вещь действительно здесь, сначала переместите ее в Odoo внутренним переносом из того места, где ее показывает Odoo.",
    "<b>The number left stock in another way.</b> It was scrapped, counted out or used in manufacturing. Bring it back the same way: from the same scrap location, by a count, by unbuilding. Or ask the administrator.":
        "<b>Номер ушел со склада другим путем.</b> Его списали в брак, сняли инвентаризацией или израсходовали в производстве. Верните его тем же путем: из того же места хранения брака, инвентаризацией, разборкой. Или обратитесь к администратору.",
    "<b>The serial number cannot be edited, duplicated or deleted.</b> Issued numbers do not change. A real mistake: the administrator uses <b>Correct Serial</b>. An unused number: leave it.":
        "<b>Серийный номер нельзя изменить, скопировать или удалить.</b> Выданные номера не меняются. Настоящая ошибка: администратор использует <b>Исправить серийный номер</b>. Неиспользованный номер: оставьте его.",
    "A number is taken when you press the button. A cancelled receipt does not give it back; the next receipt continues with the next number.":
        "Номер занимается в момент нажатия. Отмененное поступление его не возвращает; следующее поступление продолжает со следующего номера.",
    "A product cannot be created as managed. Create it first, then press \"Enable Managed Serial\".":
        "Товар нельзя создать сразу с управляемой нумерацией. Сначала создайте товар, затем нажмите " + ENABLE + ".",
    "A request key is required to issue serial numbers. Send a new unique key with each request.":
        "Для выдачи серийных номеров нужен ключ запроса. Отправляйте новый уникальный ключ с каждым запросом.",
    "A retired name cannot be changed: it stays withdrawn for good.":
        "Изъятый номер нельзя изменить: он изъят навсегда.",
    "A retired name cannot be deleted: it stays withdrawn for good.":
        "Изъятый номер нельзя удалить: он изъят навсегда.",
    "A serial counter cannot be deleted: its prefix and numbers stay reserved. To stop numbering, press \"Remove from Management\" on the product.":
        "Счетчик номеров нельзя удалить: его префикс и номера остаются закрепленными. Чтобы остановить нумерацию, нажмите " + REMOVE + " на товаре.",
    "A serial counter cannot be edited. Use \"Reconcile Counter\" on the product.":
        "Счетчик номеров нельзя изменить вручную. Нажмите «Сверить счетчик» на товаре.",
    "A thing that already has a number (a return, a repair) comes back with that number: type or scan it, or pick it from the list.":
        "Вещь, у которой уже есть номер (возврат, ремонт), возвращается с этим номером: введите или отсканируйте его либо выберите из списка.",
    "Action": "Действие",
    "Administrator action that this dialog carries out.": "Действие администратора, которое выполняет это окно.",
    "An issue request cannot be changed: it records numbers that were already issued.":
        "Запрос на выдачу нельзя изменить: в нем записаны уже выданные номера.",
    "An issue request cannot be deleted: it records numbers that were already issued.":
        "Запрос на выдачу нельзя удалить: в нем записаны уже выданные номера.",
    "Another record with number %s exists for this product. Correct one of them first.":
        "У этого товара есть другая запись с номером %s. Сначала исправьте одну из них.",
    "Apply": "Применить",
    "Can enable Managed Serial on a product, remove it, reconcile the counter and correct serial numbers.":
        "Может включать и отключать управляемую нумерацию на товаре, сверять счетчик и исправлять серийные номера.",
    "Cancel": "Отменить",
    "Close": "Закрыть",
    "Company": "Компания",
    "Company of the operation that asked for the numbers.": "Компания операции, которая запросила номера.",
    "Confirm the jump": "Подтвердить скачок",
    "Correct Serial": "Исправить серийный номер",
    "Created by": "Создано:",
    "Created on": "Дата создания:",
    "Display Name": "Отображаемое имя",
    "Document the numbers were issued for.": "Документ, для которого выданы номера.",
    "Enable Managed Serial": "Включить управляемую нумерацию",
    "For a <b>managed</b> product Odoo gives every unit its own serial number <b>&lt;internal reference&gt;-NNN</b>, for example 700645-001, 700645-002. Nobody types or invents a new number. One number is one unit, in all companies together, for good.":
        "Для товара с <b>управляемой нумерацией</b> Odoo дает каждой единице собственный серийный номер <b>&lt;внутренняя ссылка&gt;-NNN</b>, например 700645-001, 700645-002. Никто не вводит и не придумывает новый номер. Один номер — одна единица, во всех компаниях вместе и навсегда.",
    "For the administrator": "Для администратора",
    "Get a number in a receipt": "Номер в поступлении",
    "Get a number in manufacturing": "Номер в производстве",
    "How many numbers were asked for.": "Сколько номеров запрошено.",
    "ID": "ID",
    "Identifies what the numbers were issued for. The same key always returns the same numbers.":
        "Определяет, для чего выданы номера. Тот же ключ всегда возвращает те же номера.",
    "If Odoo lists numbers that a person must fix, rename them and press the button again.":
        "Если Odoo покажет номера, которые должен исправить человек, переименуйте их и нажмите кнопку еще раз.",
    "In the manufacturing order, press the button next to the Lot/Serial Number field that creates a new number. Odoo takes it from the same counter. Producing a batch gives each unit its own number the same way.":
        "В заказе на производство нажмите кнопку рядом с полем «Лот/серийный номер», которая создает новый номер. Odoo берет его из того же счетчика. Производство партии так же дает каждой единице собственный номер.",
    "Incoming line that brought this managed serial back into stock.":
        "Строка поступления, которой этот управляемый номер вернулся на склад.",
    "Internal reference %(code)s is also used by another product (%(other)s). Make it unique first.":
        "Внутренняя ссылка %(code)s есть и у другого товара (%(other)s). Сначала сделайте ее уникальной.",
    "Internal reference %s is reserved as the serial prefix of another product. Give this product another internal reference.":
        "Внутренняя ссылка %s закреплена как префикс номеров другого товара. Дайте этому товару другую внутреннюю ссылку.",
    "Internal reference at the moment the product became managed. Reserved for this product for good.":
        "Внутренняя ссылка на момент включения управляемой нумерации. Закреплена за этим товаром навсегда.",
    "Internal reference of the product when it became managed. Every number starts with it.":
        "Внутренняя ссылка товара на момент включения управляемой нумерации. С нее начинается каждый номер.",
    "Issue Request": "Запрос на выдачу",
    "Issue requests are recorded by Odoo only. Get numbers with \"Generate Serials/Lots\" in the operation.":
        "Запросы на выдачу записывает только Odoo. Номера получайте кнопкой " + GEN + " в операции.",
    "Key": "Ключ",
    "Labels printed ahead: press <b>Reconcile Counter</b> and raise the counter to the last printed number.":
        "Наклейки напечатаны заранее: нажмите <b>Сверить счетчик</b> и поднимите счетчик до последнего напечатанного номера.",
    "Last Issued Number": "Последний выданный номер",
    "Last Updated by": "Последнее обновление:",
    "Last Updated on": "Дата последнего обновления:",
    "Last number the counter gave out. It only grows.":
        "Последний номер, выданный счетчиком. Он только растет.",
    "Last number the counter gave out. The next serial number gets this number plus one.":
        "Последний номер, выданный счетчиком. Следующий серийный номер получит это число плюс один.",
    "Leave 0 to only re-read the existing numbers. Use a higher value when labels are already printed but not yet in Odoo.":
        "Оставьте 0, чтобы только перечитать существующие номера. Введите большее значение, если наклейки уже напечатаны, а номеров в Odoo еще нет.",
    "Lot": "Лот",
    "Lot/Serial": "Партия/серия",
    "Made shared between companies by %(user)s (was %(company)s). Reason: %(reason)s.":
        "Сделано общим для всех компаний: %(user)s (была компания %(company)s). Причина: %(reason)s.",
    "Make a product managed (administrator)": "Включение управляемой нумерации (администратор)",
    "Make a receipt of the same quantity, press <b>Generate Serials/Lots</b>, put the labels on and validate.":
        "Создайте поступление на то же количество, нажмите <b>Сгенерировать серийные номера/партии</b>, наклейте наклейки и подтвердите.",
    "Managed": "Управляемый",
    "Managed Number": "Управляемый номер",
    "Managed Product": "Товар с управляемой нумерацией",
    "Managed Serial": "Управляемая нумерация",
    "Managed Serial Administrator": "Администратор управляемой нумерации",
    "Managed Serial Counter": "Счетчик управляемой нумерации",
    "Managed Serial Issue Request": "Запрос на выдачу управляемых номеров",
    "Managed Serial Stock State": "Состояние управляемого номера",
    "Managed Serial enabled by %(user)s. Prefix %(prefix)s, counter starts at %(start)s.":
        "Управляемую нумерацию включил(а) %(user)s. Префикс %(prefix)s, счетчик начинается с %(start)s.",
    "Managed Serial is switched with the buttons \"Enable Managed Serial\" and \"Remove from Management\" on the product, by the administrator.":
        "Управляемую нумерацию включает и отключает администратор кнопками " + ENABLE + " и " + REMOVE + " на товаре.",
    "Managed Serial: Administrator Action": "Управляемая нумерация: действие администратора",
    "Managed Serials: How It Works": "Управляемая нумерация: как это работает",
    "Managed serial number.": "Серийный номер из управляемой нумерации.",
    "Name": "Название",
    "Name taken away by a correction. It is never given out again.":
        "Номер, изъятый исправлением. Его больше никогда не выдадут.",
    "Name the serial number gets. A managed number looks like '<internal reference>-NNN'; a name that was taken away by a correction cannot be used.":
        "Название, которое получит серийный номер. Управляемый номер выглядит как «<внутренняя ссылка>-NNN»; номер, изъятый исправлением, использовать нельзя.",
    "Needed when the counter rises by more than 1000 numbers. The counter never goes back.":
        "Нужно, когда счетчик растет больше чем на 1000 номеров. Счетчик никогда не возвращается назад.",
    "New Serial Number": "Новый серийный номер",
    "Number %s was withdrawn by an earlier correction and cannot be used again. Choose another number.":
        "Номер %s изъят прежним исправлением, и использовать его снова нельзя. Выберите другой номер.",
    "Odoo issues serial numbers '<internal reference>-NNN' for this product and accepts no other new number.":
        "Odoo сам выдает серийные номера «<внутренняя ссылка>-NNN» для этого товара и не принимает других новых номеров.",
    "Odoo issues the serial numbers of this product itself.":
        "Odoo сам выдает серийные номера этого товара.",
    "Odoo starts issuing serial numbers '<internal reference>-NNN' for this product. Existing numbers of this form are adopted, other numbers stay as they are.":
        "Odoo начинает сам выдавать серийные номера «<внутренняя ссылка>-NNN» для этого товара. Существующие номера такого вида переходят под счетчик, остальные остаются как есть.",
    "Odoo will issue the serial numbers of this product itself and accept no other new number. Continue?":
        "Odoo будет сам выдавать серийные номера этого товара и не будет принимать других новых номеров. Продолжить?",
    "Off when the product was removed from management. The prefix and the counter stay reserved.":
        "Выключено, если у товара отключили управляемую нумерацию. Префикс и счетчик остаются закрепленными.",
    "On the product, set tracking to \"By Unique Serial Number\" and fill in an internal reference that no other product has.":
        "На товаре установите отслеживание «По уникальным серийным номерам» и заполните внутреннюю ссылку, которой нет ни у одного другого товара.",
    "Only a Managed Serial Administrator can do this. Ask your administrator.":
        "Это может сделать только администратор управляемой нумерации. Обратитесь к администратору.",
    "Only members of the group \"Managed Serial Administrator\" see these buttons.":
        "Эти кнопки видят только участники группы «Администратор управляемой нумерации».",
    "Open the receipt and its detailed operations.":
        "Откройте поступление и его подробные операции.",
    "Ordinal": "Порядковый номер",
    "Origin": "Источник",
    "Place of the unit in its document: 1, 2, 3…": "Место единицы в документе: 1, 2, 3…",
    "Prefix": "Префикс",
    "Press <b>Enable Managed Serial</b>. Numbers that already look like &lt;internal reference&gt;-NNN are adopted; old and factory numbers stay and can still be picked.":
        "Нажмите <b>Включить управляемую нумерацию</b>. Номера, которые уже выглядят как &lt;внутренняя ссылка&gt;-NNN, переходят под счетчик; старые и заводские номера остаются, их по-прежнему можно выбирать.",
    "Press <b>Generate Serials/Lots</b> and enter how many units. A first number typed there is ignored: Odoo gives the next numbers itself.":
        "Нажмите <b>Сгенерировать серийные номера/партии</b> и введите количество единиц. Первый номер, введенный там, не учитывается: Odoo сам дает следующие номера.",
    "Print the labels, put them on the things, validate the receipt.":
        "Напечатайте наклейки, наклейте их на вещи, подтвердите поступление.",
    "Product": "Товар",
    "Product %(product)s has serial numbers that a person must fix first:\n%(names)s\nCorrect them with \"Correct Serial\", then reconcile the counter again.":
        "У товара %(product)s есть серийные номера, которые сначала должен исправить человек:\n%(names)s\nИсправьте их кнопкой " + CORRECT + ", затем сверьте счетчик еще раз.",
    "Product %(product)s has serial numbers that a person must fix first:\n%(names)s\nRename them, then press \"Enable Managed Serial\" again.":
        "У товара %(product)s есть серийные номера, которые сначала должен исправить человек:\n%(names)s\nПереименуйте их, затем снова нажмите " + ENABLE + ".",
    "Product %(product)s is managed and number %(name)s does not exist for it. Press \"Generate Serials/Lots\", the system will issue the number.":
        "У товара %(product)s управляемая нумерация, и номера %(name)s для него нет. Нажмите " + GEN + ", система сама выдаст номер.",
    "Product %(product)s is managed and these numbers do not exist for it:\n%(names)s\nUse \"Generate Serials/Lots\", the system will issue the numbers.":
        "У товара %(product)s управляемая нумерация, и этих номеров для него нет:\n%(names)s\nНажмите " + GEN + ", система сама выдаст номера.",
    "Product %(product)s is managed: one serial number is exactly one unit. Number %(name)s has quantity %(qty)s. Split it into lines of 1.":
        "У товара %(product)s управляемая нумерация: один серийный номер — ровно одна единица. У номера %(name)s количество %(qty)s. Разделите его на строки по 1.",
    "Product %(product)s was managed with prefix %(prefix)s. Set its internal reference back to %(prefix)s first.":
        "У товара %(product)s была управляемая нумерация с префиксом %(prefix)s. Сначала верните ему внутреннюю ссылку %(prefix)s.",
    "Product %(product)s: number %(name)s already exists but the counter does not know it. No number was issued. Ask the administrator to reconcile the counter.":
        "Товар %(product)s: номер %(name)s уже существует, но счетчик о нем не знает. Ни один номер не выдан. Попросите администратора сверить счетчик.",
    "Product %(product)s: the counter is at %(last)s and cannot be lowered. Enter a higher value, or 0 to only re-read the existing numbers.":
        "Товар %(product)s: счетчик равен %(last)s, уменьшить его нельзя. Введите большее значение или 0, чтобы только перечитать существующие номера.",
    "Product %(product)s: the counter is at %(last)s and would jump to %(new)s. The counter never goes back; %(left)s numbers would be left. If this is right, tick \"Confirm the jump\" and apply again.":
        "Товар %(product)s: счетчик равен %(last)s и скакнул бы до %(new)s. Счетчик никогда не возвращается назад; осталось бы %(left)s номеров. Если так и должно быть, отметьте «Подтвердить скачок» и примените еще раз.",
    "Product %(product)s: the serial counter is at %(last)s and the limit is %(limit)s. No number was issued. Contact the administrator.":
        "Товар %(product)s: счетчик равен %(last)s, а предел — %(limit)s. Ни один номер не выдан. Обратитесь к администратору.",
    "Product %s belongs to one company, so its serial numbers do too and cannot be shared.":
        "Товар %s принадлежит одной компании, значит, и его серийные номера тоже; сделать их общими нельзя.",
    "Product %s has a reserved serial prefix and cannot be deleted. Archive it instead.":
        "У товара %s закрепленный префикс номеров, удалить его нельзя. Заархивируйте его.",
    "Product %s has no serial counter. Ask the administrator.":
        "У товара %s нет счетчика номеров. Обратитесь к администратору.",
    "Product %s has no serial counter. Press \"Remove from Management\", then \"Enable Managed Serial\": the counter is rebuilt from the existing numbers.":
        "У товара %s нет счетчика номеров. Нажмите " + REMOVE + ", затем " + ENABLE + ": счетчик восстановится из существующих номеров.",
    "Product %s is already managed. Nothing to do.":
        "У товара %s уже управляемая нумерация. Ничего делать не нужно.",
    "Product %s is managed and has issued serial numbers: its company cannot be changed. Ask the administrator.":
        "У товара %s управляемая нумерация и выданные номера: его компанию изменить нельзя. Обратитесь к администратору.",
    "Product %s is managed: a serial number cannot be typed or imported. Press \"Generate Serials/Lots\" in the operation, the system will issue the number.":
        "У товара %s управляемая нумерация: серийный номер нельзя ввести или импортировать. Нажмите " + GEN + " в операции, система сама выдаст номер.",
    "Product %s is managed: an existing serial number cannot be moved to it. Press \"Generate Serials/Lots\" in the operation to get a number for it.":
        "У товара %s управляемая нумерация: существующий серийный номер нельзя перенести на него. Чтобы получить для него номер, нажмите " + GEN + " в операции.",
    "Product %s is managed: create its serial numbers with \"Generate Serials/Lots\" in the operation.":
        "У товара %s управляемая нумерация: его серийные номера создавайте кнопкой " + GEN + " в операции.",
    "Product %s is managed: every unit needs a serial number. Press \"Generate Serials/Lots\" or pick an existing number.":
        "У товара %s управляемая нумерация: каждой единице нужен серийный номер. Нажмите " + GEN + " или выберите существующий номер.",
    "Product %s is managed: its internal reference is the prefix of its serial numbers and cannot be changed. Ask the administrator.":
        "У товара %s управляемая нумерация: его внутренняя ссылка — префикс серийных номеров, изменить ее нельзя. Обратитесь к администратору.",
    "Product %s is managed: its tracking cannot be changed. Ask the administrator.":
        "У товара %s управляемая нумерация: его отслеживание изменить нельзя. Обратитесь к администратору.",
    "Product %s is managed: the serial number of a done operation cannot be replaced. Ask the administrator to use \"Correct Serial\".":
        "У товара %s управляемая нумерация: серийный номер в выполненной операции заменить нельзя. Попросите администратора воспользоваться " + CORRECT + ".",
    "Product %s is not managed. Nothing to remove.":
        "У товара %s нет управляемой нумерации. Отключать нечего.",
    "Product %s is not managed: Odoo does not issue numbers for it. Create its serial numbers as usual.":
        "У товара %s нет управляемой нумерации: Odoo не выдает для него номера. Создавайте его серийные номера как обычно.",
    "Product %s is not managed: change the company of its serial number as usual.":
        "У товара %s нет управляемой нумерации: компанию серийного номера меняйте как обычно.",
    "Product %s is not managed: edit the serial number as usual.":
        "У товара %s нет управляемой нумерации: серийный номер меняйте как обычно.",
    "Product %s: fill in the internal reference, without spaces at the ends, first.":
        "Товар %s: сначала заполните внутреннюю ссылку, без пробелов в начале и в конце.",
    "Product %s: set tracking to \"By Unique Serial Number\" first.":
        "Товар %s: сначала установите отслеживание «По уникальным серийным номерам».",
    "Product Moves (Stock Move Line)": "Перемещения товаров (Строка перемещения запасов)",
    "Product Variant": "Вариант товара",
    "Product of the withdrawn name.": "Товар изъятого номера.",
    "Product or company not found. Check the IDs sent in the request.":
        "Товар или компания не найдены. Проверьте идентификаторы в запросе.",
    "Product that this counter numbers.": "Товар, который нумерует этот счетчик.",
    "Product the action applies to.": "Товар, к которому относится действие.",
    "Product the numbers were issued for.": "Товар, для которого выданы номера.",
    "Products without the \"Managed Serial\" flag work as before.":
        "Товары без отметки «Управляемая нумерация» работают как раньше.",
    "Quantity": "Количество",
    "Quants": "Кванты",
    "Raise Counter To": "Поднять счетчик до",
    "Re-read the existing numbers of this product, or raise the counter when labels were printed ahead.":
        "Перечитать существующие номера этого товара или поднять счетчик, если наклейки напечатаны заранее.",
    "Reason": "Причина",
    "Reason given for the correction.": "Причина, указанная при исправлении.",
    "Reconcile Counter": "Сверить счетчик",
    "Remove from Management": "Отключить управляемую нумерацию",
    "Remove the company from this serial number, so that all companies use this one record.":
        "Убрать компанию из этого серийного номера, чтобы все компании пользовались этой одной записью.",
    "Removed from Managed Serial by %(user)s. Reason: %(reason)s. Prefix %(prefix)s and the counter stay reserved.":
        "Управляемую нумерацию отключил(а) %(user)s. Причина: %(reason)s. Префикс %(prefix)s и счетчик остаются закрепленными.",
    "Rename this serial number when it is really wrong. The old and the new name go to the history; the old name is never used again.":
        "Переименовать этот серийный номер, если он действительно ошибочный. Старый и новый номер записываются в историю; старый номер больше никогда не выдается.",
    "Request that issued this number. Set by Odoo.": "Запрос, которым выдан этот номер. Ставит Odoo.",
    "Retired Managed Serial Name": "Изъятый управляемый номер",
    "Retired names are recorded by Odoo only. Use \"Correct Serial\" on the serial number.":
        "Изъятые номера записывает только Odoo. Воспользуйтесь " + CORRECT + " на серийном номере.",
    "Returned by": "Возвращено строкой",
    "Serial Counters": "Счетчики серийных номеров",
    "Serial Numbers": "Серийные номера",
    "Serial Prefix": "Префикс номеров",
    "Serial Recount": "Пересчет без серийных номеров",
    "Serial counter reconciled by %(user)s: %(old)s → %(new)s.":
        "Счетчик номеров сверил(а) %(user)s: %(old)s → %(new)s.",
    "Serial counters are created by Odoo when a product becomes managed. Press \"Enable Managed Serial\" on the product.":
        "Счетчики номеров создает Odoo, когда на товаре включают управляемую нумерацию. Нажмите " + ENABLE + " на товаре.",
    "Serial number %(name)s of %(product)s cannot be deleted: numbers of managed products stay for good. An unused number does no harm: leave it.":
        "Серийный номер %(name)s товара %(product)s нельзя удалить: номера товаров с управляемой нумерацией остаются навсегда. Неиспользованный номер не мешает: оставьте его.",
    "Serial number %(name)s of %(product)s cannot be duplicated. Press \"Generate Serials/Lots\" in the operation to get a new number.":
        "Серийный номер %(name)s товара %(product)s нельзя скопировать. Чтобы получить новый номер, нажмите " + GEN + " в операции.",
    "Serial number %(name)s of %(product)s cannot be edited. Ask the administrator to use \"Correct Serial\".":
        "Серийный номер %(name)s товара %(product)s нельзя изменить. Попросите администратора воспользоваться " + CORRECT + ".",
    "Serial number %(name)s of %(product)s is already in use: one number is one unit. Contact the administrator.":
        "Серийный номер %(name)s товара %(product)s уже используется: один номер — одна единица. Обратитесь к администратору.",
    "Serial number %(name)s of %(product)s is already in use: this receipt does not continue a confirmed move out. Contact the administrator.":
        "Серийный номер %(name)s товара %(product)s уже используется: это поступление не продолжает подтвержденный уход со склада. Обратитесь к администратору.",
    "Serial number %(name)s of %(product)s is not in the source location. Pick the number that is there, or receive this one first.":
        "Серийного номера %(name)s товара %(product)s нет в исходном местоположении. Выберите номер, который там есть, или сначала примите этот номер.",
    "Serial number %(name)s of %(product)s left stock in another way (scrap, count, manufacturing) and cannot be received like this. Bring it back the same way, or contact the administrator.":
        "Серийный номер %(name)s товара %(product)s ушел со склада другим путем (брак, инвентаризация, производство), и так принять его нельзя. Верните его тем же путем или обратитесь к администратору.",
    "Serial number %s already exists for this product. Choose another number.":
        "Серийный номер %s у этого товара уже есть. Выберите другой номер.",
    "Serial number %s has open operations or reservations. Finish or cancel them first.":
        "У серийного номера %s есть незавершенные операции или резервы. Сначала завершите или отмените их.",
    "Serial number %s is already shared between companies. Nothing to do.":
        "Серийный номер %s уже общий для всех компаний. Ничего делать не нужно.",
    "Serial number corrected by %(user)s: %(old)s → %(new)s. Reason: %(reason)s.":
        "Серийный номер исправил(а) %(user)s: %(old)s → %(new)s. Причина: %(reason)s.",
    "Serial number that carried this name before the correction.":
        "Серийный номер, у которого было это название до исправления.",
    "Serial number the action applies to.": "Серийный номер, к которому относится действие.",
    "Serial numbers issued for this request.": "Серийные номера, выданные по этому запросу.",
    "Serial state rows are maintained by Odoo only. Move the unit with a stock operation.":
        "Состояние номеров ведет только Odoo. Переместите единицу складской операцией.",
    "Service number of a serial issued by Odoo for a managed product.":
        "Служебное число серийного номера, выданного Odoo для товара с управляемой нумерацией.",
    "Share between Companies": "Сделать общим для всех компаний",
    "Stock Move": "Движение запасов",
    "Stop issuing numbers for this product. The prefix and the counter stay reserved; enabling again continues the numbering.":
        "Остановить выдачу номеров для этого товара. Префикс и счетчик остаются закрепленными; после повторного включения нумерация продолжится.",
    "That person counts these units down in Physical Inventory.":
        "Этот человек снимает эти единицы в меню «Физическая инвентаризация».",
    "The administrator gives one person the group \"Serial Recount\" for this time.":
        "Администратор на это время дает одному человеку группу «Пересчет без серийных номеров».",
    "The administrator takes the group away again.": "Затем администратор забирает эту группу.",
    "The counter cannot go above %s. Enter a smaller number.":
        "Счетчик не может превышать %s. Введите меньшее число.",
    "The managed number of a serial is set by Odoo only. Leave this field out of the request.":
        "Управляемый номер ставит только Odoo. Не передавайте это поле в запросе.",
    "The new serial number is the same as the current one. Type another number, or cancel.":
        "Новый серийный номер совпадает с текущим. Введите другой номер или отмените.",
    "The number of Serial Numbers to generate must be greater than zero.":
        "Количество серийных номеров для создания должно быть больше нуля.",
    "The number of serial numbers to issue must be a whole number, 1 or more.":
        "Количество серийных номеров для выдачи должно быть целым числом, не меньше 1.",
    "The serial counter is out of range.": "Счетчик номеров вне допустимых пределов.",
    "Things in stock without a number": "Вещи на складе без номера",
    "This internal reference is already reserved as a serial prefix of another product. Give this product another internal reference.":
        "Эта внутренняя ссылка уже закреплена как префикс номеров другого товара. Дайте этому товару другую внутреннюю ссылку.",
    "This name is already retired. Choose another number.":
        "Этот номер уже изъят. Выберите другой номер.",
    "This product already has a serial counter.": "У этого товара уже есть счетчик номеров.",
    "This request was already processed. Open the operation again to see its serial numbers.":
        "Этот запрос уже обработан. Откройте операцию еще раз, чтобы увидеть ее серийные номера.",
    "This request was already used for something else. Start the operation again.":
        "Этот запрос уже использован для другого. Начните операцию заново.",
    "This serial number already has a state row.": "У этого серийного номера уже есть запись состояния.",
    "Transition only: can remove units of a managed product that have no serial number from an internal location to an inventory adjustment location. Empty by default; take it away from everyone when the transition is over.":
        "Только на время перехода: может снимать единицы товара с управляемой нумерацией без серийного номера с внутреннего местоположения на местоположение корректировки запасов. По умолчанию пустая; после перехода заберите ее у всех.",
    "Type the new serial number, without spaces at the ends.":
        "Введите новый серийный номер, без пробелов в начале и в конце.",
    "Units of a managed product that lie in stock without a serial number cannot be moved, delivered or scrapped. Give them numbers once:":
        "Единицы товара с управляемой нумерацией, которые лежат на складе без серийного номера, нельзя переместить, доставить или списать в брак. Дайте им номера один раз:",
    "Units of this number in internal and transit locations of all companies together. At most 1.":
        "Единицы этого номера во внутренних и транзитных местах хранения всех компаний вместе. Не больше 1.",
    "What it does": "Что это делает",
    "When Odoo refuses": "Когда Odoo отказывает",
    "Why you do this. It is written to the history.":
        "Почему вы это делаете. Запишется в историю.",
    "Write the reason for removing the product from management.":
        "Напишите причину отключения управляемой нумерации.",
    "Write the reason for the change.": "Напишите причину изменения.",
    "Write the reason for the correction.": "Напишите причину исправления.",
    "You have no access to company %s. Choose a company you work in, or ask the administrator for access.":
        "У вас нет доступа к компании %s. Выберите компанию, в которой работаете, или попросите доступ у администратора.",
    "Manufacturing Order": "Заказ на производство",
    "Produce a batch of production order": "Произвести партию производственного заказа",
}
