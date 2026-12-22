# IoT-Priprema-Klk2


## Slajd 1

INŽENJERSTVO

SOFTVERA ZA INTERNET / WEB OF

THINGS

Priprema za drugi kolokvijum

![slajd 1](IoT-Priprema-Klk2_slajdovi/slajd_01.png)


## Slajd 2

Uputstvo

◦Maksimalni broj poena na kolokvijumu će moći da se osvoji jedino ukoliko se koristi jedno zajedničko uzemljenje za sve komponente

◦Urednost rešenja će takođe biti uzeta u obzir prilikom bodovanja


## Slajd 3

Zadatak 1 – boje

◦Povezati RGB LED diodu i keypad

◦Kada korisnik unese boju preko keypad-a, uređaj treba da pošalje RGB vrednosti izabrane boje preko MQTT-a na topic /boja/set

{

"r": 255, "g": 0, "b": 0 } ◦Potrebno je pretplatiti se na ovaj topic i postaviti RGB diodu na poslednju primljenu boju

◦Poruka treba da bude objavljena sa MQTT opcijom retained = true, kako bi i uređaji koji se naknadno povežu dobili poslednju izabranu boju

◦Kada stigne nova boja, dioda treba da promeni boju


## Slajd 4

Zadatak 2 – rastojanje

◦Povezati UDS i LCD ekran

◦Svaki student treba da koristi svoj broj indeksa npr SV12_3456

◦Ciljno rastojanje zadaje se preko MQTT-a preko topic-a rastojanje/zadatak {

"target_cm": 20 }

◦Potrebno je pretplatiti se na ovaj topic i prikazati zadato rastojanje na LCD ekranu

◦Zadatak je da se približi senzoru na zadato rastojanje, ali bez prelaska granice

◦Klikom na enter se završava pokušaj, izmereno rastojanje i odstupanje od cilja se šalje na topic rastojanje/rezultat/{br_indeksa}

{

"target_cm": 20, "measured_cm": 19, "error_cm": 1 }

◦Bonus: Rezultati svih studenata mogu da se prikupljaju na topic-u rastojanje/rezultat/# i koriste za formiranje leaderboard-a


## Slajd 5

Zadatak 3 – matematički kviz

◦Povezati LCD ekran i daljinski upravljač

◦Matematički izraz šalje se na zajednički topic matematika/zadatak

{

"task_id": 1,

"expression": "1+3"

}

◦Svi uređaji su pretplaćeni na ovaj topic i prikazuju primljeni izraz na LCD ekranu

◦Rezultat se unosi preko daljinskog upravljača

◦Odgovor treba poslati na jedinstveni topic matematika/odgovor/{broj_indeksa}

{

"task_id": 1,

"answer": 4

}

◦Odgovori svih studenata mogu se pratiti preko topic-a matematika/odgovor/#

◦Bonus: Rezultati se mogu koristiti za formiranje leaderboard-a
