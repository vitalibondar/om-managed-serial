"""Polish texts for tools/build_po.py, keyed by the English message."""

PLURAL_FORMS = 'nplurals=4; plural=(n==1 ? 0 : (n%10>=2 && n%10<=4) && (n%100<12 || n%100>14) ? 1 : n!=1 && (n%10>=0 && n%10<=1) || (n%10>=5 && n%10<=9) || (n%100>=12 && n%100<=14) ? 2 : 3);'

TEXTS = {
    '%(name)s is not a valid number for %(product)s. Valid numbers look like %(sample)s. Type the number in this form.':
        '%(name)s nie jest poprawnym numerem dla produktu %(product)s. Poprawny numer wygląda tak: %(sample)s. Wpisz numer w tej postaci.',
    '<b>Correct Serial</b> (on the serial number): renames a wrong number. A reason is required; the old name is never used again.':
        '<b>Popraw numer seryjny</b> (na numerze seryjnym): zmienia błędny numer. Trzeba podać powód; starego numeru nie użyje się ponownie.',
    '<b>Every unit needs a serial number.</b> A line has no number. Press <b>Generate Serials/Lots</b>, or pick an existing number.':
        '<b>Każda sztuka musi mieć numer seryjny.</b> Pozycja nie ma numeru. Kliknij <b>Generuj numery serii/partii</b> albo wybierz istniejący numer.',
    '<b>One serial number is exactly one unit.</b> A line has a quantity above 1. Split it into lines of 1.':
        '<b>Jeden numer seryjny to dokładnie jedna sztuka.</b> Pozycja ma ilość większą niż 1. Rozdziel ją na pozycje po 1.',
    '<b>Only a Managed Serial Administrator can do this.</b> Ask the administrator.':
        '<b>To może zrobić tylko administrator numeracji zarządzanej.</b> Zwróć się do administratora.',
    '<b>Remove from Management</b> (on the product): the emergency exit. A reason is required. The numbers of the product are no longer protected; the prefix and the counter stay reserved.':
        '<b>Wyłącz numerację zarządzaną</b> (na produkcie): wyjście awaryjne. Trzeba podać powód. Numery produktu przestają być chronione; prefiks i licznik pozostają zarezerwowane.',
    '<b>Serial Counters</b> (Inventory → Configuration): the prefix and the last number of every managed product.':
        '<b>Liczniki numerów seryjnych</b> (Magazyn → Konfiguracja): prefiks i ostatni numer każdego produktu z numeracją zarządzaną.',
    '<b>Share between Companies</b> (on an old serial number that belongs to one company): makes it one record for all companies.':
        '<b>Udostępnij wszystkim firmom</b> (na starym numerze seryjnym, który należy do jednej firmy): robi z niego jeden rekord dla wszystkich firm.',
    '<b>The counter does not know the number.</b> Someone created this number around the checks. The administrator presses <b>Reconcile Counter</b>.':
        '<b>Licznik nie zna numeru.</b> Ktoś utworzył ten numer z pominięciem kontroli. Administrator klika <b>Uzgodnij licznik</b>.',
    '<b>The counter reached the limit.</b> The product has used all numbers up to 99999. Ask the administrator.':
        '<b>Licznik osiągnął limit.</b> Produkt wykorzystał wszystkie numery do 99999. Zwróć się do administratora.',
    '<b>The counter would jump.</b> The counter would grow by more than 1000 numbers. If that is right, tick "Confirm the jump" and apply again.':
        '<b>Licznik by przeskoczył.</b> Licznik wzrósłby o więcej niż 1000 numerów. Jeśli tak ma być, zaznacz „Potwierdź przeskok” i zastosuj ponownie.',
    '<b>The number does not exist for the product.</b> A new number was typed or scanned. Press <b>Generate Serials/Lots</b>, or pick a number that exists.':
        '<b>Numer nie istnieje dla produktu.</b> Wpisano lub zeskanowano nowy numer. Kliknij <b>Generuj numery serii/partii</b> albo wybierz istniejący numer.',
    '<b>The number is already in use.</b> It is already in stock, maybe in another company. Ask the administrator.':
        '<b>Numer jest już używany.</b> Jest już na stanie, być może w innej firmie. Zwróć się do administratora.',
    '<b>The number is not in the source location.</b> In Odoo this number is somewhere else. Pick the number that is here. If the thing really is here, first move it here in Odoo with an internal transfer from where Odoo shows it.':
        '<b>Numeru nie ma w lokalizacji źródłowej.</b> W Odoo ten numer jest gdzie indziej. Wybierz numer, który jest tutaj. Jeśli rzecz naprawdę jest tutaj, najpierw przenieś ją w Odoo przesunięciem wewnętrznym z miejsca, które pokazuje Odoo.',
    '<b>The number left stock in another way.</b> It was scrapped, counted out or used in manufacturing. Bring it back the same way: from the same scrap location, by a count, by unbuilding. Or ask the administrator.':
        '<b>Numer opuścił magazyn inną drogą.</b> Został zezłomowany, zdjęty inwentaryzacją albo zużyty w produkcji. Przywróć go tą samą drogą: z tej samej lokalizacji złomu, inwentaryzacją, demontażem. Albo zwróć się do administratora.',
    '<b>The serial number cannot be edited, duplicated or deleted.</b> Issued numbers do not change. A real mistake: the administrator uses <b>Correct Serial</b>. An unused number: leave it.':
        '<b>Numeru seryjnego nie można edytować, powielić ani usunąć.</b> Wydane numery się nie zmieniają. Prawdziwy błąd: administrator używa <b>Popraw numer seryjny</b>. Nieużywany numer: zostaw go.',
    'A number is taken when you press the button. A cancelled receipt does not give it back; the next receipt continues with the next number.':
        'Numer jest zajmowany w chwili kliknięcia. Anulowane przyjęcie go nie zwraca; następne przyjęcie dostaje kolejny numer.',
    'A product cannot be created as managed. Create it first, then press "Enable Managed Serial".':
        'Nie można utworzyć produktu od razu z numeracją zarządzaną. Najpierw utwórz produkt, potem kliknij „Włącz numerację zarządzaną”.',
    'A request key is required to issue serial numbers. Send a new unique key with each request.':
        'Do wydania numerów seryjnych potrzebny jest klucz żądania. Wysyłaj nowy, unikalny klucz z każdym żądaniem.',
    'A retired name cannot be changed: it stays withdrawn for good.':
        'Wycofanego numeru nie można zmienić: pozostaje wycofany na stałe.',
    'A retired name cannot be deleted: it stays withdrawn for good.':
        'Wycofanego numeru nie można usunąć: pozostaje wycofany na stałe.',
    'A serial counter cannot be deleted: its prefix and numbers stay reserved. To stop numbering, press "Remove from Management" on the product.':
        'Licznika numerów nie można usunąć: jego prefiks i numery pozostają zarezerwowane. Aby zatrzymać numerację, kliknij „Wyłącz numerację zarządzaną” na produkcie.',
    'A serial counter cannot be edited. Use "Reconcile Counter" on the product.':
        'Licznika numerów nie można edytować. Użyj przycisku „Uzgodnij licznik” na produkcie.',
    'A thing that already has a number (a return, a repair) comes back with that number: type or scan it, or pick it from the list.':
        'Rzecz, która ma już numer (zwrot, naprawa), wraca z tym numerem: wpisz go, zeskanuj albo wybierz z listy.',
    'Action':
        'Akcja',
    'Administrator action that this dialog carries out.':
        'Akcja administratora, którą wykonuje to okno.',
    'An issue request cannot be changed: it records numbers that were already issued.':
        'Żądania wydania numerów nie można zmienić: zapisuje numery, które już wydano.',
    'An issue request cannot be deleted: it records numbers that were already issued.':
        'Żądania wydania numerów nie można usunąć: zapisuje numery, które już wydano.',
    'Another record with number %s exists for this product. Correct one of them first.':
        'Dla tego produktu istnieje inny rekord z numerem %s. Najpierw popraw jeden z nich.',
    'Apply':
        'Zastosuj',
    'Can enable Managed Serial on a product, remove it, reconcile the counter and correct serial numbers.':
        'Może włączyć numerację zarządzaną na produkcie, wyłączyć ją, uzgodnić licznik i poprawiać numery seryjne.',
    'Cancel':
        'Anuluj',
    'Close':
        'Zamknij',
    'Company':
        'Firma',
    'Company of the operation that asked for the numbers.':
        'Firma operacji, która zażądała numerów.',
    'Confirm the jump':
        'Potwierdź przeskok',
    'Correct Serial':
        'Popraw numer seryjny',
    'Created by':
        'Utworzone przez',
    'Created on':
        'Data utworzenia',
    'Display Name':
        'Nazwa wyświetlana',
    'Document the numbers were issued for.':
        'Dokument, dla którego wydano numery.',
    'Enable Managed Serial':
        'Włącz numerację zarządzaną',
    'For a <b>managed</b> product Odoo gives every unit its own serial number <b>&lt;internal reference&gt;-NNN</b>, for example 700645-001, 700645-002. Nobody types or invents a new number. One number is one unit, in all companies together, for good.':
        'Dla produktu z <b>numeracją zarządzaną</b> Odoo nadaje każdej sztuce własny numer seryjny <b>&lt;odnośnik wewnętrzny&gt;-NNN</b>, na przykład 700645-001, 700645-002. Nikt nie wpisuje ani nie wymyśla nowego numeru. Jeden numer to jedna sztuka, we wszystkich firmach razem, na stałe.',
    'For the administrator':
        'Dla administratora',
    'Get a number in a receipt':
        'Numer w przyjęciu',
    'Get a number in manufacturing':
        'Numer w produkcji',
    'How many numbers were asked for.':
        'Ile numerów zażądano.',
    'ID':
        'ID',
    'Identifies what the numbers were issued for. The same key always returns the same numbers.':
        'Określa, do czego wydano numery. Ten sam klucz zawsze zwraca te same numery.',
    'If Odoo lists numbers that a person must fix, rename them and press the button again.':
        'Jeśli Odoo pokaże numery, które musi poprawić człowiek, zmień je i kliknij przycisk ponownie.',
    'In the manufacturing order, press the button next to the Lot/Serial Number field that creates a new number. Odoo takes it from the same counter. Producing a batch gives each unit its own number the same way.':
        'W zleceniu produkcyjnym kliknij przy polu Partia/Numer seryjny przycisk, który tworzy nowy numer. Odoo bierze go z tego samego licznika. Produkcja serii w ten sam sposób nadaje każdej sztuce własny numer.',
    'Incoming line that brought this managed serial back into stock.':
        'Pozycja przyjęcia, którą ten numer wrócił na stan.',
    'Internal reference %(code)s is also used by another product (%(other)s). Make it unique first.':
        'Odnośnik wewnętrzny %(code)s ma też inny produkt (%(other)s). Najpierw ustaw unikalny odnośnik.',
    'Internal reference %s is reserved as the serial prefix of another product. Give this product another internal reference.':
        'Odnośnik wewnętrzny %s jest zarezerwowany jako prefiks numerów innego produktu. Nadaj temu produktowi inny odnośnik wewnętrzny.',
    'Internal reference at the moment the product became managed. Reserved for this product for good.':
        'Odnośnik wewnętrzny z chwili włączenia numeracji zarządzanej. Zarezerwowany dla tego produktu na stałe.',
    'Internal reference of the product when it became managed. Every number starts with it.':
        'Odnośnik wewnętrzny produktu z chwili włączenia numeracji zarządzanej. Od niego zaczyna się każdy numer.',
    'Issue Request':
        'Żądanie wydania',
    'Issue requests are recorded by Odoo only. Get numbers with "Generate Serials/Lots" in the operation.':
        'Żądania wydania numerów zapisuje wyłącznie Odoo. Numery dostaniesz przyciskiem „Generuj numery serii/partii” w operacji.',
    'Key':
        'Klucz',
    'Labels printed ahead: press <b>Reconcile Counter</b> and raise the counter to the last printed number.':
        'Etykiety wydrukowane z wyprzedzeniem: kliknij <b>Uzgodnij licznik</b> i podnieś licznik do ostatniego wydrukowanego numeru.',
    'Last Issued Number':
        'Ostatni wydany numer',
    'Last Updated by':
        'Ostatnio aktualizowane przez',
    'Last Updated on':
        'Data ostatniej aktualizacji',
    'Last number the counter gave out. It only grows.':
        'Ostatni numer wydany przez licznik. Licznik tylko rośnie.',
    'Last number the counter gave out. The next serial number gets this number plus one.':
        'Ostatni numer wydany przez licznik. Następny numer seryjny dostanie tę liczbę plus jeden.',
    'Leave 0 to only re-read the existing numbers. Use a higher value when labels are already printed but not yet in Odoo.':
        'Zostaw 0, aby tylko ponownie odczytać istniejące numery. Wpisz wyższą wartość, gdy etykiety są już wydrukowane, a numerów nie ma jeszcze w Odoo.',
    'Lot':
        'Partia',
    'Lot/Serial':
        'Partia/Numer seryjny',
    'Made shared between companies by %(user)s (was %(company)s). Reason: %(reason)s.':
        'Udostępniono wszystkim firmom przez: %(user)s (wcześniej: %(company)s). Powód: %(reason)s.',
    'Make a product managed (administrator)':
        'Włączenie numeracji zarządzanej (administrator)',
    'Make a receipt of the same quantity, press <b>Generate Serials/Lots</b>, put the labels on and validate.':
        'Utwórz przyjęcie tej samej ilości, kliknij <b>Generuj numery serii/partii</b>, naklej etykiety i zatwierdź.',
    'Managed':
        'Zarządzany',
    'Managed Number':
        'Numer zarządzany',
    'Managed Product':
        'Produkt z numeracją zarządzaną',
    'Managed Serial':
        'Numeracja zarządzana',
    'Managed Serial Administrator':
        'Administrator numeracji zarządzanej',
    'Managed Serial Counter':
        'Licznik numeracji zarządzanej',
    'Managed Serial Issue Request':
        'Żądanie wydania numerów zarządzanych',
    'Managed Serial Stock State':
        'Stan numeru zarządzanego',
    'Managed Serial enabled by %(user)s. Prefix %(prefix)s, counter starts at %(start)s.':
        'Numerację zarządzaną włączył(a) %(user)s. Prefiks %(prefix)s, licznik zaczyna od %(start)s.',
    'Managed Serial is switched with the buttons "Enable Managed Serial" and "Remove from Management" on the product, by the administrator.':
        'Numerację zarządzaną włącza i wyłącza administrator przyciskami „Włącz numerację zarządzaną” i „Wyłącz numerację zarządzaną” na produkcie.',
    'Managed Serial: Administrator Action':
        'Numeracja zarządzana: akcja administratora',
    'Managed Serials: How It Works':
        'Numeracja zarządzana: jak to działa',
    'Managed serial number.':
        'Numer seryjny z numeracji zarządzanej.',
    'Manufacturing Order':
        'Zlecenie produkcyjne',
    'Name':
        'Nazwa',
    'Name taken away by a correction. It is never given out again.':
        'Numer wycofany poprawką. Nigdy nie zostanie wydany ponownie.',
    "Name the serial number gets. A managed number looks like '<internal reference>-NNN'; a name that was taken away by a correction cannot be used.":
        'Nazwa, którą dostanie numer seryjny. Numer zarządzany wygląda tak: „<odnośnik wewnętrzny>-NNN”; numeru wycofanego poprawką nie można użyć.',
    'Needed when the counter rises by more than 1000 numbers. The counter never goes back.':
        'Wymagane, gdy licznik rośnie o więcej niż 1000 numerów. Licznika nie da się cofnąć.',
    'New Serial Number':
        'Nowy numer seryjny',
    'Number %s was withdrawn by an earlier correction and cannot be used again. Choose another number.':
        'Numer %s został wycofany wcześniejszą poprawką i nie można go użyć ponownie. Wybierz inny numer.',
    "Odoo issues serial numbers '<internal reference>-NNN' for this product and accepts no other new number.":
        'Odoo samo wydaje numery seryjne „<odnośnik wewnętrzny>-NNN” dla tego produktu i nie przyjmuje innych nowych numerów.',
    'Odoo issues the serial numbers of this product itself.':
        'Odoo samo wydaje numery seryjne tego produktu.',
    "Odoo starts issuing serial numbers '<internal reference>-NNN' for this product. Existing numbers of this form are adopted, other numbers stay as they are.":
        'Odoo zaczyna samo wydawać numery seryjne „<odnośnik wewnętrzny>-NNN” dla tego produktu. Istniejące numery w tej postaci zostają przejęte, pozostałe zostają bez zmian.',
    'Odoo will issue the serial numbers of this product itself and accept no other new number. Continue?':
        'Odoo będzie samo wydawać numery seryjne tego produktu i nie przyjmie innych nowych numerów. Kontynuować?',
    'Off when the product was removed from management. The prefix and the counter stay reserved.':
        'Wyłączone, gdy produktowi wyłączono numerację zarządzaną. Prefiks i licznik pozostają zarezerwowane.',
    'On the product, set tracking to "By Unique Serial Number" and fill in an internal reference that no other product has.':
        'Na produkcie ustaw śledzenie „Wg unikalnego numeru seryjnego” i wpisz odnośnik wewnętrzny, którego nie ma żaden inny produkt.',
    'Only a Managed Serial Administrator can do this. Ask your administrator.':
        'To może zrobić tylko administrator numeracji zarządzanej. Zwróć się do administratora.',
    'Only members of the group "Managed Serial Administrator" see these buttons.':
        'Te przyciski widzą tylko członkowie grupy „Administrator numeracji zarządzanej”.',
    'Open the receipt and its detailed operations.':
        'Otwórz przyjęcie i jego szczegółowe operacje.',
    'Ordinal':
        'Numer kolejny',
    'Origin':
        'Źródło',
    'Place of the unit in its document: 1, 2, 3…':
        'Miejsce sztuki w dokumencie: 1, 2, 3…',
    'Prefix':
        'Prefiks',
    'Press <b>Enable Managed Serial</b>. Numbers that already look like &lt;internal reference&gt;-NNN are adopted; old and factory numbers stay and can still be picked.':
        'Kliknij <b>Włącz numerację zarządzaną</b>. Numery, które już wyglądają jak &lt;odnośnik wewnętrzny&gt;-NNN, zostają przejęte; stare i fabryczne numery zostają i nadal można je wybierać.',
    'Press <b>Generate Serials/Lots</b> and enter how many units. A first number typed there is ignored: Odoo gives the next numbers itself.':
        'Kliknij <b>Generuj numery serii/partii</b> i wpisz liczbę sztuk. Wpisany tam pierwszy numer jest pomijany: Odoo samo nadaje kolejne numery.',
    'Print the labels, put them on the things, validate the receipt.':
        'Wydrukuj etykiety, naklej je na rzeczy, zatwierdź przyjęcie.',
    'Produce a batch of production order':
        'Wyprodukuj serię z zlecenia produkcji',
    'Product':
        'Produkt',
    'Product %(product)s has serial numbers that a person must fix first:\n%(names)s\nCorrect them with "Correct Serial", then reconcile the counter again.':
        'Produkt %(product)s ma numery seryjne, które najpierw musi poprawić człowiek:\n%(names)s\nPopraw je przyciskiem „Popraw numer seryjny”, potem ponownie uzgodnij licznik.',
    'Product %(product)s has serial numbers that a person must fix first:\n%(names)s\nRename them, then press "Enable Managed Serial" again.':
        'Produkt %(product)s ma numery seryjne, które najpierw musi poprawić człowiek:\n%(names)s\nZmień je, potem ponownie kliknij „Włącz numerację zarządzaną”.',
    'Product %(product)s is managed and number %(name)s does not exist for it. Press "Generate Serials/Lots", the system will issue the number.':
        'Produkt %(product)s ma numerację zarządzaną, a numer %(name)s dla niego nie istnieje. Kliknij „Generuj numery serii/partii”, system sam wyda numer.',
    'Product %(product)s is managed and these numbers do not exist for it:\n%(names)s\nUse "Generate Serials/Lots", the system will issue the numbers.':
        'Produkt %(product)s ma numerację zarządzaną, a te numery dla niego nie istnieją:\n%(names)s\nKliknij „Generuj numery serii/partii”, system sam wyda numery.',
    'Product %(product)s is managed: one serial number is exactly one unit. Number %(name)s has quantity %(qty)s. Split it into lines of 1.':
        'Produkt %(product)s ma numerację zarządzaną: jeden numer seryjny to dokładnie jedna sztuka. Numer %(name)s ma ilość %(qty)s. Rozdziel go na pozycje po 1.',
    'Product %(product)s was managed with prefix %(prefix)s. Set its internal reference back to %(prefix)s first.':
        'Produkt %(product)s miał numerację zarządzaną z prefiksem %(prefix)s. Najpierw przywróć odnośnik wewnętrzny %(prefix)s.',
    'Product %(product)s: number %(name)s already exists but the counter does not know it. No number was issued. Ask the administrator to reconcile the counter.':
        'Produkt %(product)s: numer %(name)s już istnieje, ale licznik o nim nie wie. Nie wydano żadnego numeru. Poproś administratora o uzgodnienie licznika.',
    'Product %(product)s: the counter is at %(last)s and cannot be lowered. Enter a higher value, or 0 to only re-read the existing numbers.':
        'Produkt %(product)s: licznik ma wartość %(last)s i nie można go zmniejszyć. Wpisz wyższą wartość albo 0, aby tylko ponownie odczytać istniejące numery.',
    'Product %(product)s: the counter is at %(last)s and would jump to %(new)s. The counter never goes back; %(left)s numbers would be left. If this is right, tick "Confirm the jump" and apply again.':
        'Produkt %(product)s: licznik ma wartość %(last)s i przeskoczyłby do %(new)s. Licznika nie da się cofnąć; zostałoby %(left)s numerów. Jeśli tak ma być, zaznacz „Potwierdź przeskok” i zastosuj ponownie.',
    'Product %(product)s: the serial counter is at %(last)s and the limit is %(limit)s. No number was issued. Contact the administrator.':
        'Produkt %(product)s: licznik ma wartość %(last)s, a limit to %(limit)s. Nie wydano żadnego numeru. Zwróć się do administratora.',
    'Product %s belongs to one company, so its serial numbers do too and cannot be shared.':
        'Produkt %s należy do jednej firmy, więc jego numery seryjne też; nie można ich udostępnić wszystkim firmom.',
    'Product %s has a reserved serial prefix and cannot be deleted. Archive it instead.':
        'Produkt %s ma zarezerwowany prefiks numerów i nie można go usunąć. Zamiast tego go zarchiwizuj.',
    'Product %s has no serial counter. Ask the administrator.':
        'Produkt %s nie ma licznika numerów. Zwróć się do administratora.',
    'Product %s has no serial counter. Press "Remove from Management", then "Enable Managed Serial": the counter is rebuilt from the existing numbers.':
        'Produkt %s nie ma licznika numerów. Kliknij „Wyłącz numerację zarządzaną”, potem „Włącz numerację zarządzaną”: licznik zostanie odtworzony z istniejących numerów.',
    'Product %s is already managed. Nothing to do.':
        'Produkt %s ma już numerację zarządzaną. Nic nie trzeba robić.',
    'Product %s is managed and has issued serial numbers: its company cannot be changed. Ask the administrator.':
        'Produkt %s ma numerację zarządzaną i wydane numery: nie można zmienić jego firmy. Zwróć się do administratora.',
    'Product %s is managed: a serial number cannot be typed or imported. Press "Generate Serials/Lots" in the operation, the system will issue the number.':
        'Produkt %s ma numerację zarządzaną: numeru seryjnego nie można wpisać ani zaimportować. Kliknij „Generuj numery serii/partii” w operacji, system sam wyda numer.',
    'Product %s is managed: an existing serial number cannot be moved to it. Press "Generate Serials/Lots" in the operation to get a number for it.':
        'Produkt %s ma numerację zarządzaną: nie można przenieść na niego istniejącego numeru seryjnego. Aby dostać dla niego numer, kliknij „Generuj numery serii/partii” w operacji.',
    'Product %s is managed: create its serial numbers with "Generate Serials/Lots" in the operation.':
        'Produkt %s ma numerację zarządzaną: jego numery seryjne twórz przyciskiem „Generuj numery serii/partii” w operacji.',
    'Product %s is managed: every unit needs a serial number. Press "Generate Serials/Lots" or pick an existing number.':
        'Produkt %s ma numerację zarządzaną: każda sztuka musi mieć numer seryjny. Kliknij „Generuj numery serii/partii” albo wybierz istniejący numer.',
    'Product %s is managed: its internal reference is the prefix of its serial numbers and cannot be changed. Ask the administrator.':
        'Produkt %s ma numerację zarządzaną: jego odnośnik wewnętrzny jest prefiksem numerów seryjnych i nie można go zmienić. Zwróć się do administratora.',
    'Product %s is managed: its tracking cannot be changed. Ask the administrator.':
        'Produkt %s ma numerację zarządzaną: nie można zmienić sposobu śledzenia. Zwróć się do administratora.',
    'Product %s is managed: the serial number of a done operation cannot be replaced. Ask the administrator to use "Correct Serial".':
        'Produkt %s ma numerację zarządzaną: w wykonanej operacji nie można podmienić numeru seryjnego. Poproś administratora o użycie „Popraw numer seryjny”.',
    'Product %s is not managed. Nothing to remove.':
        'Produkt %s nie ma numeracji zarządzanej. Nie ma czego wyłączać.',
    'Product %s is not managed: Odoo does not issue numbers for it. Create its serial numbers as usual.':
        'Produkt %s nie ma numeracji zarządzanej: Odoo nie wydaje dla niego numerów. Twórz jego numery seryjne jak zwykle.',
    'Product %s is not managed: change the company of its serial number as usual.':
        'Produkt %s nie ma numeracji zarządzanej: firmę numeru seryjnego zmień jak zwykle.',
    'Product %s is not managed: edit the serial number as usual.':
        'Produkt %s nie ma numeracji zarządzanej: numer seryjny edytuj jak zwykle.',
    'Product %s: fill in the internal reference, without spaces at the ends, first.':
        'Produkt %s: najpierw uzupełnij odnośnik wewnętrzny, bez spacji na początku i na końcu.',
    'Product %s: set tracking to "By Unique Serial Number" first.':
        'Produkt %s: najpierw ustaw śledzenie „Wg unikalnego numeru seryjnego”.',
    'Product Moves (Stock Move Line)':
        'Przesunięcia produktu (pozycja przesunięcia zasobów)',
    'Product Variant':
        'Wariant produktu',
    'Product of the withdrawn name.':
        'Produkt wycofanego numeru.',
    'Product or company not found. Check the IDs sent in the request.':
        'Nie znaleziono produktu lub firmy. Sprawdź identyfikatory wysłane w żądaniu.',
    'Product that this counter numbers.':
        'Produkt, który numeruje ten licznik.',
    'Product the action applies to.':
        'Produkt, którego dotyczy akcja.',
    'Product the numbers were issued for.':
        'Produkt, dla którego wydano numery.',
    'Products without the "Managed Serial" flag work as before.':
        'Produkty bez znacznika „Numeracja zarządzana” działają jak dotąd.',
    'Quantity':
        'Ilość',
    'Quants':
        'Kwanty',
    'Raise Counter To':
        'Podnieś licznik do',
    'Re-read the existing numbers of this product, or raise the counter when labels were printed ahead.':
        'Ponownie odczytaj istniejące numery tego produktu albo podnieś licznik, gdy etykiety wydrukowano z wyprzedzeniem.',
    'Reason':
        'Powód',
    'Reason given for the correction.':
        'Powód podany przy poprawce.',
    'Reconcile Counter':
        'Uzgodnij licznik',
    'Remove from Management':
        'Wyłącz numerację zarządzaną',
    'Remove the company from this serial number, so that all companies use this one record.':
        'Usuń firmę z tego numeru seryjnego, aby wszystkie firmy używały tego jednego rekordu.',
    'Removed from Managed Serial by %(user)s. Reason: %(reason)s. Prefix %(prefix)s and the counter stay reserved.':
        'Numerację zarządzaną wyłączył(a) %(user)s. Powód: %(reason)s. Prefiks %(prefix)s i licznik pozostają zarezerwowane.',
    'Rename this serial number when it is really wrong. The old and the new name go to the history; the old name is never used again.':
        'Zmień ten numer seryjny, gdy naprawdę jest błędny. Stary i nowy numer trafiają do historii; starego numeru nie użyje się ponownie.',
    'Request that issued this number. Set by Odoo.':
        'Żądanie, które wydało ten numer. Ustawia je Odoo.',
    'Retired Managed Serial Name':
        'Wycofany numer zarządzany',
    'Retired names are recorded by Odoo only. Use "Correct Serial" on the serial number.':
        'Wycofane numery zapisuje wyłącznie Odoo. Użyj „Popraw numer seryjny” na numerze seryjnym.',
    'Returned by':
        'Zwrócone pozycją',
    'Serial Counters':
        'Liczniki numerów seryjnych',
    'Serial Numbers':
        'Numery seryjne',
    'Serial Prefix':
        'Prefiks numerów',
    'Serial Recount':
        'Przeliczenie bez numerów seryjnych',
    'Serial counter reconciled by %(user)s: %(old)s → %(new)s.':
        'Licznik numerów uzgodnił(a) %(user)s: %(old)s → %(new)s.',
    'Serial counters are created by Odoo when a product becomes managed. Press "Enable Managed Serial" on the product.':
        'Liczniki numerów tworzy Odoo przy włączeniu numeracji zarządzanej na produkcie. Kliknij „Włącz numerację zarządzaną” na produkcie.',
    'Serial number %(name)s of %(product)s cannot be deleted: numbers of managed products stay for good. An unused number does no harm: leave it.':
        'Numeru seryjnego %(name)s produktu %(product)s nie można usunąć: numery produktów z numeracją zarządzaną zostają na stałe. Nieużywany numer nie szkodzi: zostaw go.',
    'Serial number %(name)s of %(product)s cannot be duplicated. Press "Generate Serials/Lots" in the operation to get a new number.':
        'Numeru seryjnego %(name)s produktu %(product)s nie można powielić. Aby dostać nowy numer, kliknij „Generuj numery serii/partii” w operacji.',
    'Serial number %(name)s of %(product)s cannot be edited. Ask the administrator to use "Correct Serial".':
        'Numeru seryjnego %(name)s produktu %(product)s nie można edytować. Poproś administratora o użycie „Popraw numer seryjny”.',
    'Serial number %(name)s of %(product)s is already in use: one number is one unit. Contact the administrator.':
        'Numer seryjny %(name)s produktu %(product)s jest już używany: jeden numer to jedna sztuka. Zwróć się do administratora.',
    'Serial number %(name)s of %(product)s is already in use: this receipt does not continue a confirmed move out. Contact the administrator.':
        'Numer seryjny %(name)s produktu %(product)s jest już używany: to przyjęcie nie jest kontynuacją potwierdzonego wydania. Zwróć się do administratora.',
    'Serial number %(name)s of %(product)s is not in the source location. Pick the number that is there, or receive this one first.':
        'Numeru seryjnego %(name)s produktu %(product)s nie ma w lokalizacji źródłowej. Wybierz numer, który tam jest, albo najpierw przyjmij ten numer.',
    'Serial number %(name)s of %(product)s left stock in another way (scrap, count, manufacturing) and cannot be received like this. Bring it back the same way, or contact the administrator.':
        'Numer seryjny %(name)s produktu %(product)s opuścił magazyn inną drogą (złomowanie, inwentaryzacja, produkcja) i nie można go tak przyjąć. Przywróć go tą samą drogą albo zwróć się do administratora.',
    'Serial number %s already exists for this product. Choose another number.':
        'Numer seryjny %s już istnieje dla tego produktu. Wybierz inny numer.',
    'Serial number %s has open operations or reservations. Finish or cancel them first.':
        'Numer seryjny %s ma otwarte operacje lub rezerwacje. Najpierw je zakończ albo anuluj.',
    'Serial number %s is already shared between companies. Nothing to do.':
        'Numer seryjny %s jest już wspólny dla wszystkich firm. Nic nie trzeba robić.',
    'Serial number corrected by %(user)s: %(old)s → %(new)s. Reason: %(reason)s.':
        'Numer seryjny poprawił(a) %(user)s: %(old)s → %(new)s. Powód: %(reason)s.',
    'Serial number that carried this name before the correction.':
        'Numer seryjny, który miał tę nazwę przed poprawką.',
    'Serial number the action applies to.':
        'Numer seryjny, którego dotyczy akcja.',
    'Serial numbers issued for this request.':
        'Numery seryjne wydane dla tego żądania.',
    'Serial state rows are maintained by Odoo only. Move the unit with a stock operation.':
        'Stany numerów prowadzi wyłącznie Odoo. Przesuń sztukę operacją magazynową.',
    'Service number of a serial issued by Odoo for a managed product.':
        'Numer służbowy numeru seryjnego wydanego przez Odoo dla produktu z numeracją zarządzaną.',
    'Share between Companies':
        'Udostępnij wszystkim firmom',
    'Stock Move':
        'Przesunięcie',
    'Stop issuing numbers for this product. The prefix and the counter stay reserved; enabling again continues the numbering.':
        'Zatrzymaj wydawanie numerów dla tego produktu. Prefiks i licznik pozostają zarezerwowane; ponowne włączenie kontynuuje numerację.',
    'That person counts these units down in Physical Inventory.':
        'Ta osoba zdejmuje te sztuki ze stanu w menu „Magazyn fizyczny”.',
    'The administrator gives one person the group "Serial Recount" for this time.':
        'Administrator na ten czas daje jednej osobie grupę „Przeliczenie bez numerów seryjnych”.',
    'The administrator takes the group away again.':
        'Potem administrator odbiera tę grupę.',
    'The counter cannot go above %s. Enter a smaller number.':
        'Licznik nie może przekroczyć %s. Wpisz mniejszą liczbę.',
    'The managed number of a serial is set by Odoo only. Leave this field out of the request.':
        'Numer zarządzany ustawia wyłącznie Odoo. Pomiń to pole w żądaniu.',
    'The new serial number is the same as the current one. Type another number, or cancel.':
        'Nowy numer seryjny jest taki sam jak obecny. Wpisz inny numer albo anuluj.',
    'The number of Serial Numbers to generate must be greater than zero.':
        'Liczba numerów seryjnych do wygenerowania musi być większa od zera.',
    'The number of serial numbers to issue must be a whole number, 1 or more.':
        'Liczba numerów seryjnych do wydania musi być liczbą całkowitą, co najmniej 1.',
    'The serial counter is out of range.':
        'Licznik numerów jest poza dozwolonym zakresem.',
    'Things in stock without a number':
        'Rzeczy na stanie bez numeru',
    'This internal reference is already reserved as a serial prefix of another product. Give this product another internal reference.':
        'Ten odnośnik wewnętrzny jest już zarezerwowany jako prefiks numerów innego produktu. Nadaj temu produktowi inny odnośnik wewnętrzny.',
    'This name is already retired. Choose another number.':
        'Ten numer jest już wycofany. Wybierz inny numer.',
    'This product already has a serial counter.':
        'Ten produkt ma już licznik numerów.',
    'This request was already processed. Open the operation again to see its serial numbers.':
        'To żądanie zostało już obsłużone. Otwórz operację ponownie, aby zobaczyć jej numery seryjne.',
    'This request was already used for something else. Start the operation again.':
        'To żądanie zostało już użyte do czegoś innego. Rozpocznij operację od nowa.',
    'This serial number already has a state row.':
        'Ten numer seryjny ma już rekord stanu.',
    'Transition only: can remove units of a managed product that have no serial number from an internal location to an inventory adjustment location. Empty by default; take it away from everyone when the transition is over.':
        'Tylko na czas przejścia: może zdjąć sztuki produktu z numeracją zarządzaną, które nie mają numeru seryjnego, z lokalizacji wewnętrznej na lokalizację korekt inwentaryzacyjnych. Domyślnie nikt nie ma tego uprawnienia; po zakończeniu przejścia odbierz je wszystkim.',
    'Type the new serial number, without spaces at the ends.':
        'Wpisz nowy numer seryjny, bez spacji na początku i na końcu.',
    'Units of a managed product that lie in stock without a serial number cannot be moved, delivered or scrapped. Give them numbers once:':
        'Sztuk produktu z numeracją zarządzaną, które leżą na stanie bez numeru seryjnego, nie można przesuwać, wydawać ani złomować. Nadaj im numery jeden raz:',
    'Units of this number in internal and transit locations of all companies together. At most 1.':
        'Sztuki tego numeru w lokalizacjach wewnętrznych i tranzytowych wszystkich firm razem. Najwyżej 1.',
    'What it does':
        'Co to robi',
    'When Odoo refuses':
        'Gdy Odoo odmawia',
    'Why you do this. It is written to the history.':
        'Dlaczego to robisz. Zostanie zapisane w historii.',
    'Write the reason for removing the product from management.':
        'Wpisz powód wyłączenia numeracji zarządzanej.',
    'Write the reason for the change.':
        'Wpisz powód zmiany.',
    'Write the reason for the correction.':
        'Wpisz powód poprawki.',
    'You have no access to company %s. Choose a company you work in, or ask the administrator for access.':
        'Nie masz dostępu do firmy %s. Wybierz firmę, w której pracujesz, albo poproś administratora o dostęp.',
}
