import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec=importlib.util.spec_from_file_location('updater',Path(__file__).resolve().parents[1]/'scripts/ensure_latest.py')
u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u)

def package(extra=None):
    files={'VERSION':'0.1.13','SKILL.md':'new rules','SKILL.en.md':'new rules','LICENSE':'license','scripts/ensure_latest.py':'# new updater'}
    files.update(extra or {})
    files['manifest.json']=json.dumps(list(files)+['manifest.json'])
    data=io.BytesIO()
    with zipfile.ZipFile(data,'w') as z:
        for n,v in files.items():z.writestr(u.PREFIX+n,v)
    return data.getvalue()

class Updates(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'skill';self.root.mkdir()
        (self.root/'VERSION').write_text('0.1.12');(self.root/'SKILL.md').write_text('old rules')
        (self.root/'private.json').write_text('keep private')
        self.data=package();self.calls=[]
    def loader(self,url):
        self.calls.append(url)
        name='standard-stock-search-v0.1.13.zip'
        base='https://github.com/'+u.REPO+'/releases/download/v0.1.13/'
        if url==u.API:return json.dumps(dict(tag_name='v0.1.13',assets=[dict(name=n,browser_download_url=base+n) for n in (name,name+'.sha256')])).encode()
        return hashlib.sha256(self.data).hexdigest().encode() if url.endswith('.sha256') else self.data
    def test_latest_no_download(self):
        (self.root/'VERSION').write_text('0.1.13')
        r=u.ensure(self.root,loader=self.loader)
        self.assertTrue(r['ready']);self.assertEqual(len(self.calls),1)
    def test_update_and_backup_preserves_private(self):
        r=u.ensure(self.root,loader=self.loader)
        self.assertTrue(r['ready']);self.assertTrue(r['reload_required'])
        self.assertEqual((self.root/'VERSION').read_text(),'0.1.13')
        self.assertEqual((Path(r['backup'])/'SKILL.md').read_text(),'old rules')
        self.assertEqual((self.root/'private.json').read_text(),'keep private')
    def test_check_only_does_not_install(self):
        self.assertFalse(u.ensure(self.root,True,self.loader)['ready'])
        self.assertEqual(len(self.calls),1)
    def test_checksum_failure(self):
        def bad(url):return b'0'*64 if url.endswith('.sha256') else self.loader(url)
        with self.assertRaises(ValueError):u.ensure(self.root,loader=bad)
        self.assertEqual((self.root/'VERSION').read_text(),'0.1.12')
    def test_unsafe_archive_and_version_rejected(self):
        self.data=package({'../escape':'bad'})
        with self.assertRaises(ValueError):u.ensure(self.root,loader=self.loader)
        self.assertFalse((self.root.parent/'escape').exists())
        data=package().replace(b'0.1.13',b'0.1.12')
        with self.assertRaises(Exception):u.unpack(data,self.root,'v0.1.13')
    def test_managed_symlink_rejected(self):
        (self.root/'SKILL.md').unlink();outside=Path(self.tmp.name)/'outside';outside.write_text('outside')
        (self.root/'SKILL.md').symlink_to(outside)
        with self.assertRaises(ValueError):u.ensure(self.root,loader=self.loader)
        self.assertEqual(outside.read_text(),'outside')
    def test_replacement_failure_rolls_back(self):
        actual=os.replace;count=0
        def fail_once(src,dest):
            nonlocal count
            count+=1
            if count==3:raise OSError('simulated write failure')
            return actual(src,dest)
        with patch.object(u.os,'replace',side_effect=fail_once),self.assertRaises(OSError):u.ensure(self.root,loader=self.loader)
        self.assertEqual((self.root/'SKILL.md').read_text(),'old rules')
        self.assertEqual((self.root/'VERSION').read_text(),'0.1.12')
    def test_concurrent_update_blocked(self):
        lock=self.root.parent/('.'+self.root.name+'.update-lock');lock.mkdir()
        with self.assertRaises(FileExistsError):u.ensure(self.root,loader=self.loader)
        self.assertTrue(lock.exists())
    def test_local_newer_no_downgrade(self):
        (self.root/'VERSION').write_text('0.2.0')
        self.assertFalse(u.ensure(self.root,loader=self.loader)['ready'])
        self.assertEqual(len(self.calls),1)
    def test_network_error_stops(self):
        with self.assertRaises(OSError):u.ensure(self.root,loader=lambda _:(_ for _ in ()).throw(OSError('offline')))
        self.assertEqual((self.root/'SKILL.md').read_text(),'old rules')
    def test_filled_template_preserved(self):
        asset=self.root/'assets/采购需求模板.xlsx';asset.parent.mkdir()
        xml='<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="5"><c r="A5" t="inlineStr"><is><t>private order</t></is></c></row></sheetData></worksheet>'
        with zipfile.ZipFile(asset,'w') as z:z.writestr('xl/worksheets/sheet1.xml',xml)
        original=asset.read_bytes();self.data=package({'assets/采购需求模板.xlsx':'replacement'})
        with self.assertRaises(ValueError):u.ensure(self.root,loader=self.loader)
        self.assertEqual(asset.read_bytes(),original)

if __name__=='__main__':unittest.main()
