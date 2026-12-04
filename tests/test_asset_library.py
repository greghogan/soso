from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from soso.assets import asset_fetch, asset_library, asset_research, asset_sync


class AssetLibraryTests(unittest.TestCase):
    def test_named_links_availability_filters_and_no_copies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root/'assets'/'cache'
            cache.parent.mkdir()
            manifests = root/'manifests'
            manifests.mkdir()
            manifest = manifests/'external-assets.json'
            photo = b'a photo fixture'
            digest = sha256(photo).hexdigest()
            (manifests/'events.json').write_text(json.dumps({'events':[{'slug':'example-b','name':'Example B'}]}))
            manifest.write_text(json.dumps({'assets':[{
                'id':'photo', 'sha256':digest, 'legacy_path':'events/example-b/2027/assets/science.jpg',
                'url':'https://example.org/path/photo%20credit.jpg', 'checksums':{'size':len(photo)},
            }]}))
            target = cache/asset_sync.key(digest)
            target.parent.mkdir(parents=True)
            target.write_bytes(photo)
            pdf = root/'worksheet & notes.pdf'
            pdf.write_bytes(b'worksheet data')
            pdf_digest, _ = asset_research.archive_file(pdf, cache)
            cached_pdf = cache/asset_sync.key(pdf_digest)
            cached_pdf.unlink()

            index, n, missing = asset_library.publish_index(root, cache, manifest)
            self.assertEqual((n,missing), (2,1))
            self.assertEqual(index.parent.relative_to(root).as_posix(), 'private-resources/asset-library')
            self.assertEqual(index.stat().st_mode & 0o777, 0o600)
            aliases = list((index.parent/'files').glob('*/*'))
            self.assertEqual(len(aliases), 1)
            alias, = aliases
            self.assertFalse(alias.is_symlink())
            self.assertEqual(alias.name, 'photo credit.jpg')
            self.assertTrue(alias.samefile(target))
            html = index.read_text()
            self.assertIn('photo%20credit.jpg', html)
            self.assertIn('worksheet &amp; notes.pdf', html)
            self.assertIn('data-event="example-b"', html)
            self.assertIn('<option value="example-b">Example B</option>', html)
            self.assertIn('<td data-label="Event"><span>Example B</span></td>', html)
            self.assertIn('data-status="Missing"', html)
            self.assertNotIn('<summary>SHA-256</summary>', html)
            self.assertNotIn(f'<code>{digest}</code>', html)
            self.assertIn('min-width:9rem;white-space:nowrap', html)
            self.assertIn('<span class="host">example.org</span>', html)
            self.assertIn('col.col-source{width:14rem}', html)
            self.assertIn('min-width:64rem;table-layout:fixed', html)
            self.assertNotIn('src="http', html)
            self.assertEqual(pdf.read_bytes(), b'worksheet data')
            self.assertEqual(asset_library.publish_index(root,cache,manifest)[1:], (2,1))
            target.unlink()
            target.write_bytes(photo)
            self.assertFalse(alias.samefile(target))
            asset_library.publish_index(root, cache, manifest)
            self.assertTrue(alias.samefile(target))

    def test_research_provenance_links_and_shared_event_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root/'assets'/'cache'
            cache.parent.mkdir()
            manifest = root/'build-assets.json'
            manifest.write_text('{"assets": []}')
            collection = root/'example-bc'
            collection.mkdir()
            path = collection/'working.pdf'
            path.write_bytes(b'a shared event fixture')
            sha, _ = asset_research.archive_file(path,cache)
            records = asset_research.research_records(cache)
            records[0]['library'] = {'title': 'Shared rules worksheet',
                                      'publisher_page': 'https://example.org/resources',
                                      'origin': 'Research working file'}
            asset_research._save_catalog(cache,records)
            row, = asset_library.inventory(root,cache,manifest,{'example-b':'Example B','example-c':'Example C'})
            self.assertEqual(row['title'],'Shared rules worksheet')
            self.assertEqual(row['events'],['example-b','example-c'])
            self.assertEqual(row['page'],'https://example.org/resources')
            self.assertEqual(row['url'],'')  # A publisher page is not a byte-for-byte download.
            self.assertEqual(row['sha'],sha)
            self.assertEqual(asset_library.citation_key('https://arxiv.org/html/2505.16921v1'),
                             asset_library.citation_key('https://arxiv.org/pdf/2505.16921v1.pdf'))

    def test_generated_soft_link_can_migrate_but_unowned_files_are_preserved(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'cache'
            source.write_bytes(b'file')
            link = root/'named.pdf'
            link.symlink_to(os.path.relpath(source, link.parent))
            asset_library.link_asset(link, source, None)
            self.assertFalse(link.is_symlink())
            self.assertTrue(link.samefile(source))
            link.unlink()
            link.write_bytes(b'not generated')
            with self.assertRaisesRegex(ValueError, 'existing file'):
                asset_library.link_asset(link, source, None)
            self.assertEqual(link.read_bytes(), b'not generated')

    def test_index_only_does_not_read_fetch_credentials(self):
        with (
            patch('sys.argv', ['asset_fetch','--index-only']),
            patch.dict(asset_fetch.os.environ, {}, clear=True),
            patch.object(asset_fetch,'refresh_library') as refresh,
            patch.object(asset_sync,'records') as records,
            patch.object(asset_fetch,'PublicSources') as public,
            patch.object(asset_sync,'configured_destination') as destination,
        ):
            asset_fetch.main()
        refresh.assert_called_once()
        records.assert_not_called()
        public.assert_not_called()
        destination.assert_not_called()

    def test_browser_filter_script_matches_text_event_and_status(self):
        fixture = r'''
const assert=require('node:assert/strict');
const control = id => ({id,value:'',addEventListener(event,f){this[event]=f},focus(){}});
const fields = Object.fromEntries(['event','source','type','kind','status','query','count','reset'].map(x=>[x,control(x)]));
const row = (textContent,event,status) => ({textContent,dataset:{name:textContent,event,eventLabel:event,source:'a.test',type:'PDF',kind:'Research',status}});
const samples = [row('Rickards Remote Sensing 2027','remote-sensing-b|remote-sensing-c','Available'),
                 row('Rickards Water Quality 2027','water-quality-b','Missing')];
const sorted=[];
const handlers={};
const file='file:///tmp/index.html';
global.location=new URL(file+'#event=remote-sensing-b&q=Rickards');
global.history={state:null,replaceState(s,t,url){global.location=new URL(url);}};
global.window={addEventListener(event,fn){handlers[event]=fn;}};
const sort = Object.assign(control('sort'),{dataset:{sort:'status'},parentElement:{
 removeAttribute(){},setAttribute(k,v){this[k]=v}
}});
global.document={getElementById:id=>fields[id],querySelectorAll:q=>q==='tbody tr'?samples:[sort],
 querySelector:()=>({appendChild(row){sorted.push(row.dataset.status)}})};
'''
        scenarios = '''
assert.equal(fields.event.value,'remote-sensing-b');
assert.equal(fields.query.value,'Rickards');
assert.deepEqual(samples.map(x=>x.hidden), [false,true]);
fields.event.value=''; fields.query.value='rickards 2027'; fields.query.input();
assert.equal(location.hash,'#q=rickards+2027');
assert.deepEqual(samples.map(x=>x.hidden), [false,false]);
fields.event.value='remote-sensing-c'; fields.event.input();
assert.deepEqual(samples.map(x=>x.hidden), [false,true]);
fields.status.value='Missing'; fields.status.input();
assert.deepEqual(samples.map(x=>x.hidden), [true,true]);
assert.equal(location.hash,'#q=rickards+2027&event=remote-sensing-c&status=Missing');
global.location=new URL(file+'#event=water-quality-b&status=Missing'); handlers.hashchange();
assert.deepEqual(samples.map(x=>x.hidden), [true,false]);
fields.reset.click();
assert.equal(location.href,file);
assert.deepEqual(samples.map(x=>x.hidden), [false,false]);
sort.click();
assert.deepEqual(sorted.splice(0), ['Available','Missing']);
sort.click();
assert.equal(sort.parentElement['aria-sort'],'descending');
assert.deepEqual(sorted, ['Missing','Available']);
'''
        script = asset_library.SCRIPT.split('<script>',1)[1].split('</script>',1)[0]
        subprocess.run(['node','-e',fixture+script+scenarios], check=True)


if __name__ == '__main__':
    unittest.main()
