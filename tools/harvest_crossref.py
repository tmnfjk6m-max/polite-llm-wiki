#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""有禮貌LLM Wiki — Crossref 候選採集腳本。

用法：python3 tools/harvest_crossref.py
輸出：目前目錄下 crossref_candidates.json（各查詢標籤對應 Crossref items）。
注意：僅取得候選書目，入表前仍須逐條查證與去重；不得未核即標已核。
"""
import urllib.request, urllib.parse, json, time, os, sys
OUT='crossref_candidates.json'
QUERIES = {
 'C_cn1':'Chinese politeness face mianzi harmony',
 'C_cn2':'礼貌 礼仪 敬语 汉语 语用',
 'C_cn3':'中国人际关系 人情 面子 客气 礼貌',
 'C_cn4':'应用文 书信 格式 敬语 称谓',
 'C_tw1':'台灣 禮貌 語言 敬語 稱謂 書信',
 'C_tw2':'華語 語用 禮貌 請求 道歉 拒絕',
 'C_hk1':'香港 禮貌 書信 應用文 敬語',
 'C_ov1':'overseas Chinese politeness email business etiquette',
 'C_cmp1':'Chinese English politeness contrast cross-cultural',
 'C_cls1':'Chinese classics ritual li etiquette letter writing chidu',
 'J_cls1':'日本 書簡 往来物 手紙 歷史',
 'J_cls2':'Japanese letter writing classical epistolary',
 'J_keigo1':'敬語 指針 文化庁 敬語教育',
 'J_keigo2':'Japanese honorifics keigo pragmatics',
 'J_biz1':'ビジネス メール 敬語 マナー',
 'J_biz2':'Japanese business etiquette email honorifics',
 'J_let1':'手紙 文例 時候の挨拶 頭語 結語',
 'J_let2':'Japanese letter writing manual 手紙の書き方',
 'W_cls1':'etiquette manners conduct of life history 19th century',
 'W_cls2':'letter writing manual epistolary art 18th 19th century',
 'W_th1':'politeness theory Brown Levinson face',
 'W_th2':'politeness principle Leech Grice pragmatics',
 'W_biz1':'business email etiquette professional writing',
 'W_biz2':'cover letter correspondence business communication politeness',
 'W_inst1':'netiquette social media etiquette online politeness',
 'W_inst2':'university writing center email etiquette',
 'W_oth1':'business etiquette Canada Australia Ireland New Zealand',
 'E_fr1':'politesse savoir-vivre étiquette française',
 'E_fr2':'formules de politesse lettre correspondance',
 'E_de1':'Höflichkeit Etikette Knigge',
 'E_de2':'Briefstil Korrespondenz Höflichkeit',
 'E_es1':'cortesía etiqueta protocolo español',
 'E_es2':'tratamiento correspondencia cartas cortesía',
 'E_it1':'galateo buone maniere cortesia italiana',
 'E_eu1':'beleefdheid etiquette correspondentie',
 'E_eu2':'hövlighet etikett artighet',
 'E_eu3':'grzeczność savoir-vivre korespondencja',
 'E_eu4':'вежливость этикет переписка',
 'E_eu5':'politeness cross-European comparative',
 'X_th1':'cross-cultural politeness comparative pragmatics',
 'X_th2':'intercultural communication politeness face',
 'X_pro1':'diplomatic protocol etiquette',
 'X_pro2':'international etiquette protocol business'
}
UA={'User-Agent':'polite-llm-wiki-builder/0.1 (open bibliographic harvester)'}
def fetch(label,q):
    params={'query.bibliographic':q,'rows':100}
    url='https://api.crossref.org/works?'+urllib.parse.urlencode(params)
    for i in range(4):
        try:
            req=urllib.request.Request(url,headers=UA)
            with urllib.request.urlopen(req,timeout=60) as r:
                d=json.load(r)
            return d['message']['items']
        except Exception as e:
            print('retry',label,i,e,flush=True); time.sleep(12*(i+1))
    return []
data=json.load(open(OUT)) if os.path.exists(OUT) else {}
for label,q in QUERIES.items():
    if label in data and data[label]: continue
    t=time.time(); items=fetch(label,q)
    data[label]=items
    json.dump(data,open(OUT,'w'),ensure_ascii=False)
    print(label,'got',len(items),'t',round(time.time()-t,1),flush=True)
    time.sleep(5)
print('DONE total',sum(len(v) for v in data.values()))
