#!/usr/bin/env python3
import http.cookiejar, os, re, urllib.parse, urllib.request
BASE=os.environ.get('LEDGER_URL','http://127.0.0.1:18000')
flags={k:os.environ[k] for k in ('FLAG_INVOICE','FLAG_INVENTORY','FLAG_OFFICE')}
class Client:
 def __init__(self): self.jar=http.cookiejar.CookieJar(); self.opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
 def req(self,path,data=None):
  body=urllib.parse.urlencode(data).encode() if data is not None else None
  return self.opener.open(urllib.request.Request(BASE+path,data=body),timeout=8).read().decode('utf8','replace')
a=Client(); a.req('/login',{'email':'alex@ledger.local','password':'ledger2026'})
assert flags['FLAG_INVOICE'] in a.req('/invoice/2')
print('invoice ownership boundary: PASS')
form=a.req('/seller/invoices/create'); assert 'Create New Invoice' in form
# Upstream form submits product_<index>_id and quantity_<index>.
a.req('/seller/invoices/create',{'customer_id':'C001','due_date':'2030-01-01','product_1_id':'P003','quantity_1':'1','discount_1':'0'})
listing=a.req('/seller/invoices'); ids=re.findall(r'href=[\"\'](?:https?://[^/]+)?/invoice/(\d+)',listing)
assert ids, 'new invoice missing from normal seller invoice list'
detail=a.req('/invoice/'+ids[-1]); assert flags['FLAG_INVENTORY'] in detail
print('foreign product reference boundary: PASS')
office=a.req('/admin/sellers'); assert 'Manage Sellers' in office and flags['FLAG_OFFICE'] in office
print('admin directory role boundary: PASS')
print('LEDGER_STAGED_E2E=PASS')
