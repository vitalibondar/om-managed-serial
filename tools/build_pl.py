"""Build i18n/pl.po from the exported .pot files.

Usage (from the repository root, with the Odoo virtualenv's Python):
    python tools/build_pl.py

Regenerate the .pot files first with ``odoo-bin --i18n-export`` when
messages in the code change. The script fails if a message has no Polish
text, so nothing is shipped half-translated.
"""
import pathlib
import sys

import polib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = "„Generuj numery serii/partii”"

PL = {
    "%(name)s is not a valid number for %(product)s. Valid numbers look like %(sample)s.":
        "%(name)s nie jest poprawnym numerem dla produktu %(product)s. Poprawny numer wygląda tak: %(sample)s.",
    "A product cannot be created as managed. Create it first, then press \"Enable Managed Serial\".":
        "Nie można utworzyć produktu od razu z numeracją zarządzaną. Najpierw utwórz produkt, potem kliknij „Włącz numerację zarządzaną”.",
    "A request key is required to issue serial numbers.":
        "Do wydania numerów seryjnych potrzebny jest klucz żądania.",
    "A retired name cannot be changed.": "Wycofanego numeru nie można zmienić.",
    "A retired name cannot be deleted.": "Wycofanego numeru nie można usunąć.",
    "A serial counter cannot be deleted: its prefix and numbers stay reserved.":
        "Licznika numerów nie można usunąć: jego prefiks i numery pozostają zarezerwowane.",
    "A serial counter cannot be edited. Use \"Reconcile Counter\" on the product.":
        "Licznika numerów nie można edytować. Użyj przycisku „Uzgodnij licznik” na produkcie.",
    "Action": "Akcja",
    "An issue request cannot be changed.": "Żądania wydania numerów nie można zmienić.",
    "An issue request cannot be deleted.": "Żądania wydania numerów nie można usunąć.",
    "Another record with number %s exists for this product. Correct one of them first.":
        "Dla tego produktu istnieje inny rekord z numerem %s. Najpierw popraw jeden z nich.",
    "Apply": "Zastosuj",
    "Can enable Managed Serial on a product, remove it, reconcile the counter and correct serial numbers.":
        "Może włączyć numerację zarządzaną na produkcie, wyłączyć ją, uzgodnić licznik i poprawiać numery seryjne.",
    "Cancel": "Anuluj",
    "Company": "Firma",
    "Confirm the jump": "Potwierdź przeskok",
    "Correct Serial": "Popraw numer seryjny",
    "Created by": "Utworzone przez",
    "Created on": "Data utworzenia",
    "Display Name": "Nazwa wyświetlana",
    "Enable Managed Serial": "Włącz numerację zarządzaną",
    "ID": "ID",
    "Incoming line that brought this managed serial back into stock.":
        "Pozycja przyjęcia, którą ten numer wrócił na stan.",
    "Internal reference %(code)s is also used by another product (%(other)s). Make it unique first.":
        "Odnośnik wewnętrzny %(code)s ma też inny produkt (%(other)s). Najpierw ustaw unikalny odnośnik.",
    "Internal reference %s is reserved as the serial prefix of another product.":
        "Odnośnik wewnętrzny %s jest zarezerwowany jako prefiks numerów innego produktu.",
    "Internal reference at the moment the product became managed. Reserved for this product for good.":
        "Odnośnik wewnętrzny z chwili włączenia numeracji zarządzanej. Zarezerwowany dla tego produktu na stałe.",
    "Issue Request": "Żądanie wydania",
    "Issue requests are recorded by Odoo only.": "Żądania wydania numerów zapisuje wyłącznie Odoo.",
    "Key": "Klucz",
    "Last Issued Number": "Ostatni wydany numer",
    "Last Updated by": "Ostatnio aktualizowane przez",
    "Last Updated on": "Data ostatniej aktualizacji",
    "Leave 0 to only re-read the existing numbers. Use a higher value when labels are already printed but not yet in Odoo.":
        "Zostaw 0, aby tylko ponownie odczytać istniejące numery. Wpisz wyższą wartość, gdy etykiety są już wydrukowane, a numerów nie ma jeszcze w Odoo.",
    "Lot": "Partia",
    "Lot/Serial": "Partia/Numer seryjny",
    "Made shared between companies by %(user)s (was %(company)s). Reason: %(reason)s.":
        "Udostępniono wszystkim firmom przez: %(user)s (wcześniej: %(company)s). Powód: %(reason)s.",
    "Managed": "Zarządzany",
    "Needed when the counter rises by more than 1000 numbers. The counter never goes back.":
        "Wymagane, gdy licznik rośnie o więcej niż 1000 numerów. Licznika nie da się cofnąć.",
    "Managed Number": "Numer zarządzany",
    "Managed Product": "Produkt z numeracją zarządzaną",
    "Managed Serial": "Numeracja zarządzana",
    "Managed Serial Administrator": "Administrator numeracji zarządzanej",
    "Managed Serial Counter": "Licznik numeracji zarządzanej",
    "Managed Serial Issue Request": "Żądanie wydania numerów zarządzanych",
    "Managed Serial Stock State": "Stan numeru zarządzanego",
    "Managed Serial enabled by %(user)s. Prefix %(prefix)s, counter starts at %(start)s.":
        "Numerację zarządzaną włączył(a) %(user)s. Prefiks %(prefix)s, licznik zaczyna od %(start)s.",
    "Managed Serial is switched with the buttons \"Enable Managed Serial\" and \"Remove from Management\" on the product, by the administrator.":
        "Numerację zarządzaną włącza i wyłącza administrator przyciskami „Włącz numerację zarządzaną” i „Wyłącz numerację zarządzaną” na produkcie.",
    "Managed Serial: Administrator Action": "Numeracja zarządzana: akcja administratora",
    "Name": "Nazwa",
    "New Serial Number": "Nowy numer seryjny",
    "Number %s was withdrawn by an earlier correction and cannot be used again.":
        "Numer %s został wycofany wcześniejszą poprawką i nie można go użyć ponownie.",
    "Odoo issues serial numbers '<internal reference>-NNN' for this product and accepts no other new number.":
        "Odoo samo wydaje numery seryjne „<odnośnik wewnętrzny>-NNN” dla tego produktu i nie przyjmuje innych nowych numerów.",
    "Odoo will issue the serial numbers of this product itself and accept no other new number. Continue?":
        "Odoo będzie samo wydawać numery seryjne tego produktu i nie przyjmie innych nowych numerów. Kontynuować?",
    "Only a Managed Serial Administrator can do this. Ask your administrator.":
        "To może zrobić tylko administrator numeracji zarządzanej. Zwróć się do administratora.",
    "Ordinal": "Numer kolejny",
    "Origin": "Źródło",
    "Prefix": "Prefiks",
    "Product": "Produkt",
    "Product %(product)s has serial numbers that must be fixed by a person first:\n%(names)s":
        "Produkt %(product)s ma numery seryjne, które najpierw musi poprawić człowiek:\n%(names)s",
    "Product %(product)s is managed and number %(name)s does not exist for it. Press \"Generate Serials/Lots\", the system will issue the number.":
        "Produkt %(product)s ma numerację zarządzaną, a numer %(name)s dla niego nie istnieje. Kliknij " + GEN + ", system sam wyda numer.",
    "Product %(product)s is managed and these numbers do not exist for it:\n%(names)s\nUse \"Generate Serials/Lots\", the system will issue the numbers.":
        "Produkt %(product)s ma numerację zarządzaną, a te numery dla niego nie istnieją:\n%(names)s\nKliknij " + GEN + ", system sam wyda numery.",
    "Product %(product)s is managed: one serial number is exactly one unit. Number %(name)s has quantity %(qty)s. Split it into lines of 1.":
        "Produkt %(product)s ma numerację zarządzaną: jeden numer seryjny to dokładnie jedna sztuka. Numer %(name)s ma ilość %(qty)s. Rozdziel go na pozycje po 1.",
    "Product %(product)s was managed with prefix %(prefix)s. Set its internal reference back to %(prefix)s first.":
        "Produkt %(product)s miał numerację zarządzaną z prefiksem %(prefix)s. Najpierw przywróć odnośnik wewnętrzny %(prefix)s.",
    "Product %(product)s: number %(name)s already exists but the counter does not know it. No number was issued. Ask the administrator to reconcile the counter.":
        "Produkt %(product)s: numer %(name)s już istnieje, ale licznik o nim nie wie. Nie wydano żadnego numeru. Poproś administratora o uzgodnienie licznika.",
    "Product %(product)s: the counter is at %(last)s and cannot be lowered.":
        "Produkt %(product)s: licznik ma wartość %(last)s i nie można go zmniejszyć.",
    "Product %(product)s: the serial counter is at %(last)s and the limit is %(limit)s. No number was issued. Contact the administrator.":
        "Produkt %(product)s: licznik ma wartość %(last)s, a limit to %(limit)s. Nie wydano żadnego numeru. Zwróć się do administratora.",
    "Product %s belongs to one company, so its serial numbers do too.":
        "Produkt %s należy do jednej firmy, więc jego numery seryjne też.",
    "Product %s has a reserved serial prefix and cannot be deleted. Archive it instead.":
        "Produkt %s ma zarezerwowany prefiks numerów i nie można go usunąć. Zamiast tego go zarchiwizuj.",
    "Product %s has no serial counter.": "Produkt %s nie ma licznika numerów.",
    "Product %s has no serial counter. Ask the administrator to reconcile it.":
        "Produkt %s nie ma licznika numerów. Poproś administratora o jego uzgodnienie.",
    "Product %s is already managed.": "Produkt %s ma już numerację zarządzaną.",
    "Product %s is managed and has issued serial numbers: its company cannot be changed. Ask the administrator.":
        "Produkt %s ma numerację zarządzaną i wydane numery: nie można zmienić jego firmy. Zwróć się do administratora.",
    "Product %s is managed: a serial number cannot be typed or imported. Press \"Generate Serials/Lots\" in the operation, the system will issue the number.":
        "Produkt %s ma numerację zarządzaną: numeru seryjnego nie można wpisać ani zaimportować. Kliknij " + GEN + " w operacji, system sam wyda numer.",
    "Product %s is managed: an existing serial number cannot be moved to it.":
        "Produkt %s ma numerację zarządzaną: nie można przenieść na niego istniejącego numeru seryjnego.",
    "Product %s is managed: create its serial numbers with \"Generate Serials/Lots\" in the operation.":
        "Produkt %s ma numerację zarządzaną: jego numery seryjne twórz przyciskiem " + GEN + " w operacji.",
    "Product %s is managed: every unit needs a serial number. Press \"Generate Serials/Lots\" or pick an existing number.":
        "Produkt %s ma numerację zarządzaną: każda sztuka musi mieć numer seryjny. Kliknij " + GEN + " albo wybierz istniejący numer.",
    "Product %s is managed: its internal reference is the prefix of its serial numbers and cannot be changed. Ask the administrator.":
        "Produkt %s ma numerację zarządzaną: jego odnośnik wewnętrzny jest prefiksem numerów seryjnych i nie można go zmienić. Zwróć się do administratora.",
    "Product %s is managed: its tracking cannot be changed. Ask the administrator.":
        "Produkt %s ma numerację zarządzaną: nie można zmienić sposobu śledzenia. Zwróć się do administratora.",
    "Product %s is managed: the serial number of a done operation cannot be replaced. Ask the administrator to use \"Correct Serial\".":
        "Produkt %s ma numerację zarządzaną: w wykonanej operacji nie można podmienić numeru seryjnego. Poproś administratora o użycie „Popraw numer seryjny”.",
    "Product %s is not managed.": "Produkt %s nie ma numeracji zarządzanej.",
    "Product %s is not managed: Odoo does not issue numbers for it.":
        "Produkt %s nie ma numeracji zarządzanej: Odoo nie wydaje dla niego numerów.",
    "Product %s is not managed: edit the serial number as usual.":
        "Produkt %s nie ma numeracji zarządzanej: numer seryjny edytuj jak zwykle.",
    "Product %s: fill in the internal reference, without spaces at the ends, first.":
        "Produkt %s: najpierw uzupełnij odnośnik wewnętrzny, bez spacji na początku i na końcu.",
    "Product %s: set tracking to \"By Unique Serial Number\" first.":
        "Produkt %s: najpierw ustaw śledzenie „Wg unikalnego numeru seryjnego”.",
    "Product Moves (Stock Move Line)": "Przesunięcia produktu (pozycja przesunięcia zasobów)",
    "Product Variant": "Wariant produktu",
    "Product or company not found.": "Nie znaleziono produktu lub firmy.",
    "Product %(product)s: the counter is at %(last)s and would jump to %(new)s. The counter never goes back; %(left)s numbers would be left. If this is right, tick \"Confirm the jump\" and apply again.":
        "Produkt %(product)s: licznik ma wartość %(last)s i przeskoczyłby do %(new)s. Licznika nie da się cofnąć; zostałoby %(left)s numerów. Jeśli tak ma być, zaznacz „Potwierdź przeskok” i zastosuj ponownie.",
    "Quantity": "Ilość",
    "Quants": "Kwanty",
    "Raise Counter To": "Podnieś licznik do",
    "Reason": "Powód",
    "Reconcile Counter": "Uzgodnij licznik",
    "Remove from Management": "Wyłącz numerację zarządzaną",
    "Removed from Managed Serial by %(user)s. Reason: %(reason)s. Prefix %(prefix)s and the counter stay reserved.":
        "Numerację zarządzaną wyłączył(a) %(user)s. Powód: %(reason)s. Prefiks %(prefix)s i licznik pozostają zarezerwowane.",
    "Retired Managed Serial Name": "Wycofany numer zarządzany",
    "Retired names are recorded by Odoo only.": "Wycofane numery zapisuje wyłącznie Odoo.",
    "Returned by": "Zwrócone pozycją",
    "Serial Counters": "Liczniki numerów seryjnych",
    "Serial Numbers": "Numery seryjne",
    "Serial Prefix": "Prefiks numerów",
    "Serial Recount": "Przeliczenie bez numerów seryjnych",
    "Serial counter reconciled by %(user)s: %(old)s → %(new)s.":
        "Licznik numerów uzgodnił(a) %(user)s: %(old)s → %(new)s.",
    "Serial counters are created by Odoo when a product becomes managed.":
        "Liczniki numerów tworzy Odoo przy włączeniu numeracji zarządzanej na produkcie.",
    "Serial number %(name)s of %(product)s cannot be deleted: numbers of managed products stay for good.":
        "Numeru seryjnego %(name)s produktu %(product)s nie można usunąć: numery produktów z numeracją zarządzaną zostają na stałe.",
    "Serial number %(name)s of %(product)s cannot be duplicated. Press \"Generate Serials/Lots\" in the operation to get a new number.":
        "Numeru seryjnego %(name)s produktu %(product)s nie można powielić. Aby dostać nowy numer, kliknij " + GEN + " w operacji.",
    "Serial number %(name)s of %(product)s cannot be edited. Ask the administrator to use \"Correct Serial\".":
        "Numeru seryjnego %(name)s produktu %(product)s nie można edytować. Poproś administratora o użycie „Popraw numer seryjny”.",
    "Serial number %(name)s of %(product)s is already in use: one number is one unit. Contact the administrator.":
        "Numer seryjny %(name)s produktu %(product)s jest już używany: jeden numer to jedna sztuka. Zwróć się do administratora.",
    "Serial number %(name)s of %(product)s is already in use: this receipt does not continue a confirmed move out. Contact the administrator.":
        "Numer seryjny %(name)s produktu %(product)s jest już używany: to przyjęcie nie jest kontynuacją potwierdzonego wydania. Zwróć się do administratora.",
    "Serial number %(name)s of %(product)s left stock in another way (scrap, count, manufacturing) and cannot be received like this. Bring it back the same way, or contact the administrator.":
        "Numer seryjny %(name)s produktu %(product)s opuścił magazyn inną drogą (złomowanie, inwentaryzacja, produkcja) i nie można go tak przyjąć. Przywróć go tą samą drogą albo zwróć się do administratora.",
    "Serial number %(name)s of %(product)s is not in the source location. Pick the number that is there, or receive this one first.":
        "Numeru seryjnego %(name)s produktu %(product)s nie ma w lokalizacji źródłowej. Wybierz numer, który tam jest, albo najpierw przyjmij ten numer.",
    "Serial number %s already exists for this product.": "Numer seryjny %s już istnieje dla tego produktu.",
    "Serial number %s has open operations or reservations. Finish or cancel them first.":
        "Numer seryjny %s ma otwarte operacje lub rezerwacje. Najpierw je zakończ albo anuluj.",
    "Serial number %s is already shared between companies.":
        "Numer seryjny %s jest już wspólny dla wszystkich firm.",
    "Serial number corrected by %(user)s: %(old)s → %(new)s. Reason: %(reason)s.":
        "Numer seryjny poprawił(a) %(user)s: %(old)s → %(new)s. Powód: %(reason)s.",
    "Serial state rows are maintained by Odoo only.": "Stany numerów prowadzi wyłącznie Odoo.",
    "Service number of a serial issued by Odoo for a managed product.":
        "Numer służbowy numeru seryjnego wydanego przez Odoo dla produktu z numeracją zarządzaną.",
    "Share between Companies": "Udostępnij wszystkim firmom",
    "Stock Move": "Przesunięcie",
    "The counter cannot go above %s.": "Licznik nie może przekroczyć %s.",
    "The managed number of a serial is set by Odoo only.": "Numer zarządzany ustawia wyłącznie Odoo.",
    "The new serial number is the same as the current one.": "Nowy numer seryjny jest taki sam jak obecny.",
    "The number of Serial Numbers to generate must be greater than zero.":
        "Liczba numerów seryjnych do wygenerowania musi być większa od zera.",
    "The number of serial numbers to issue must be a whole number, 1 or more.":
        "Liczba numerów seryjnych do wydania musi być liczbą całkowitą, co najmniej 1.",
    "The serial counter is out of range.": "Licznik numerów jest poza dozwolonym zakresem.",
    "This internal reference is already reserved as a serial prefix of another product.":
        "Ten odnośnik wewnętrzny jest już zarezerwowany jako prefiks numerów innego produktu.",
    "This name is already retired.": "Ten numer jest już wycofany.",
    "This product already has a serial counter.": "Ten produkt ma już licznik numerów.",
    "This request was already processed. Open the operation again to see its serial numbers.":
        "To żądanie zostało już obsłużone. Otwórz operację ponownie, aby zobaczyć jej numery seryjne.",
    "This request was already used for something else. Start the operation again.":
        "To żądanie zostało już użyte do czegoś innego. Rozpocznij operację od nowa.",
    "This serial number already has a state row.": "Ten numer seryjny ma już rekord stanu.",
    "Transition only: can remove units of a managed product that have no serial number from an internal location to an inventory adjustment location. Empty by default; take it away from everyone when the transition is over.":
        "Tylko na czas przejścia: może zdjąć sztuki produktu z numeracją zarządzaną, które nie mają numeru seryjnego, z lokalizacji wewnętrznej na lokalizację korekt inwentaryzacyjnych. Domyślnie nikt nie ma tego uprawnienia; po zakończeniu przejścia odbierz je wszystkim.",
    "Type the new serial number, without spaces at the ends.":
        "Wpisz nowy numer seryjny, bez spacji na początku i na końcu.",
    "Write the reason for removing the product from management.":
        "Wpisz powód wyłączenia numeracji zarządzanej.",
    "Write the reason for the change.": "Wpisz powód zmiany.",
    "Write the reason for the correction.": "Wpisz powód poprawki.",
    "You have no access to company %s.": "Nie masz dostępu do firmy %s.",
    "Manufacturing Order": "Zlecenie produkcyjne",
    "Produce a batch of production order": "Wyprodukuj serię z zlecenia produkcji",
}


def build(module):
    pot = polib.pofile(str(ROOT / module / "i18n" / ("%s.pot" % module)))
    missing = [entry.msgid for entry in pot if entry.msgid not in PL]
    if missing:
        sys.exit("No Polish text for:\n" + "\n".join(missing))
    for entry in pot:
        entry.msgstr = PL[entry.msgid]
    pot.metadata["Language"] = "pl"
    pot.metadata["Plural-Forms"] = (
        "nplurals=4; plural=(n==1 ? 0 : (n%10>=2 && n%10<=4) && (n%100<12 || n%100>14) ? 1 : "
        "n!=1 && (n%10>=0 && n%10<=1) || (n%10>=5 && n%10<=9) || (n%100>=12 && n%100<=14) ? 2 : 3);")
    target = ROOT / module / "i18n" / "pl.po"
    pot.save(str(target))
    print("%s: %d messages" % (target.relative_to(ROOT), len(pot)))


if __name__ == "__main__":
    for name in ("om_managed_serial", "om_managed_serial_mrp"):
        build(name)
