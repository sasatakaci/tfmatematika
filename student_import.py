import io, unicodedata, re
import pandas as pd

def norm(s):
    s=unicodedata.normalize('NFKD',str(s).lower().strip())
    return ''.join(c for c in s if not unicodedata.combining(c)).replace(' ','').replace('_','')

def parse(raw):
    df=pd.read_excel(io.BytesIO(raw),dtype=str,keep_default_na=False)
    aliases={'ime':['ime','firstname','име'],'prezime':['prezime','lastname','презиме'],'indeks':['brojindeksa','brojindexa','indeks','index','indexno','бројиндекса'],'email':['email','e-mail','mail','е-маил']}
    cols={}
    for k,opts in aliases.items():
        hits=[c for c in df.columns if norm(c) in opts]
        if len(hits)!=1:raise ValueError('Nedostaje ili je nejasna kolona: '+k)
        cols[k]=hits[0]
    records=[];seen=set()
    for i,r in df.iterrows():
        a,b,c,d=[str(r[cols[k]]).strip() for k in aliases]
        if not any((a,b,c,d)):continue
        c=re.sub(r'\s+','',c)
        if not a or not b or not c:raise ValueError(f'Red {i+2}: ime, prezime i indeks su obavezni.')
        if c in seen:raise ValueError(f'Red {i+2}: duplikat indeksa {c}.')
        if d and not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',d):raise ValueError(f'Red {i+2}: neispravan email.')
        seen.add(c);records.append((c,a+' '+b,d))
    return records

def import_ui(st,db,chosen):
    with st.expander('Excel uvoz studenata',expanded=True):
        st.caption('Kolone: Ime, Prezime, Broj indeksa, Email. Indeks čuvajte kao tekst. Prazan email je dozvoljen.')
        buf=io.BytesIO();pd.DataFrame(columns=['Ime','Prezime','Broj indeksa','Email']).to_excel(buf,index=False,engine='xlsxwriter')
        st.download_button('Preuzmi prazan Excel šablon',buf.getvalue(),'studenti_sablon.xlsx')
        f=st.file_uploader('Excel spisak studenata',type=['xlsx'],key='student_xlsx')
        if not f:return
        try: records=parse(f.getvalue())
        except Exception as e:st.error(str(e));return
        st.dataframe(pd.DataFrame(records,columns=['Indeks','Student','Email']),hide_index=True)
        update=st.checkbox('Ažuriraj ime i email postojećih studenata',value=False)
        if st.button('Potvrdi uvoz na izabrani predmet',disabled=not records):
            try:
                with db() as c:
                    for idx,name,email in records:
                        c.execute('INSERT OR IGNORE INTO students(index_no,full_name,email) VALUES (?,?,?)',(idx,name,email))
                        if update:c.execute('UPDATE students SET full_name=?,email=? WHERE index_no=?',(name,email,idx))
                        sid=c.execute('SELECT id FROM students WHERE index_no=?',(idx,)).fetchone()['id']
                        c.execute('INSERT OR IGNORE INTO enrollments(course_id,student_id) VALUES (?,?)',(chosen,sid))
                st.success(f'Obrađeno {len(records)} studenata. Postojeći bodovi i aktivnosti su sačuvani.')
            except Exception as e:st.error('Uvoz nije izvršen: '+type(e).__name__)
