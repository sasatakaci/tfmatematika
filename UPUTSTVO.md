# TF Matematika 2.0 — pilot
1. Sačuvaj postojeći GitHub kod i preuzmi postojeću SQLite bazu iz kartice Izvoz. Ne briši stari deployment.
2. U novoj grani ili privatnom test repozitorijumu postavi app.py, backend.py, review.py i requirements.txt u koren.
3. Na Supabase kreiraj projekat, iz Connect kopiraj PostgreSQL session pooler URI (port 5432), zameni placeholder lozinkom. Koristi privatnu bazu; ne izlaži tabele kroz javni API (isključi Data API ili ograniči pristup). 
4. Na Streamlit Community Cloud kreiraj test aplikaciju, main file app.py. U Advanced settings / Secrets unesi:
```toml
APP_PASSWORD = "duga-jedinstvena-lozinka"
DATABASE_URL = "postgresql://...?...sslmode=require"
OPENAI_API_KEY = "sk-..."
OPENAI_MODEL = "gpt-4.1"
```
URI mora biti stvarni URI iz Supabase, sa pravilno kodiranom lozinkom; dodaj sslmode=require ako nedostaje. Bez DATABASE_URL koristi se lokalna SQLite baza (nije trajna na cloud hostingu). API ključ se dobija na platform.openai.com; API se naplaćuje odvojeno. Nikad ne stavljaj tajne na GitHub.
5. Prvo testiraj sa izmišljenim studentima. Kreiraj predmet, događaj, studente, grupu i kriterijume. U AI kartici učitaj zbirni PDF, odaberi raspon strana i studenta, sačuvaj. Ponovi za svaki rad. AI pregledaj, proveri oznake i JSON, verifikuj. Izvoz omogućava ZIP backup svih tabela i PDF verzija.
6. Lokalno: pip install -r requirements.txt; napravi .streamlit/secrets.toml sa istim podešavanjima; streamlit run app.py.

Ograničenja: automatsko razdvajanje nije implementirano (ručni raspon); korekcije se uređuju kroz JSON; nema automatskog vraćanja ZIP backupa, migracije stare baze, Excel uvoza ni automatskog prelaska na sledeći rad. Originalni kod ima limit tri ponovljena K1/K2, ne uključuje ZI; ostavljen nepromenjen. AI koordinate su približne, PDF font može loše prikazati matematičke Unicode simbole. Komentari su u UI i PDF anotacijama, ne svi na štampanoj strani. Ne koristiti stvarne studentske radove dok fakultet ne odobri obradu i spoljne servise; zajednička lozinka je samo pilot zaštita, ne individualni nalozi. Nije testirano sa živom bazom/API-jem. 

## Verzija 2.1
Zameni fajlove u test grani, uključujući novi student_import.py i requirements.txt. Napravi backup pre pokretanja. Aplikacija dodaje kolonu is_test postojećoj tabeli events i kreira Matematiku 1 (2026/27) i Prvi test kolokvijum (24.11.2026, 30 poena). Datum je preuzet iz ranijeg plana probnog kolokvijuma. Probni rezultat ne ulazi u zvanične ocene ni limit izlazaka. U kartici Studenti preuzmi Excel šablon i uvezi spisak; u Unos rezultata izaberi probni događaj. Grupni unos aktivnosti je u istoj kartici. Aktivnosti se čuvaju po predmetu i godini. Stvarni rezultati nisu unapred uneseni.
