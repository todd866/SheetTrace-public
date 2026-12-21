"""Create a pair of synthetic books with one shared window. No external data."""
from pathlib import Path
from zipfile import ZipFile

def make(path, last):
    cells=''.join(f'<row r="{i}"><c r="A{i}"><v>{v}</v></c></row>'
                  for i,v in enumerate([1.2,2.4,3.6,4.8,5.1,6.3,last],1))
    ns='http://schemas.openxmlformats.org/'
    rel=ns+'officeDocument/2006/relationships'
    main=ns+'spreadsheetml/2006/main'
    types='application/vnd.openxmlformats-officedocument.spreadsheetml.'
    def relationship(kind,target):
        return (f'<Relationships xmlns="{ns}package/2006/relationships">'
                f'<Relationship Id="rId1" Type="{rel}/{kind}" Target="{target}"/></Relationships>')
    with ZipFile(path,'x') as z:
        z.writestr('[Content_Types].xml', f'<Types xmlns="{ns}package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          f'<Override PartName="/xl/workbook.xml" ContentType="{types}sheet.main+xml"/>'
          f'<Override PartName="/xl/worksheets/sheet1.xml" ContentType="{types}worksheet+xml"/></Types>')
        z.writestr('_rels/.rels',relationship('officeDocument','xl/workbook.xml'))
        z.writestr('xl/_rels/workbook.xml.rels',relationship('worksheet','worksheets/sheet1.xml'))
        z.writestr('xl/workbook.xml',f'<workbook xmlns="{main}" xmlns:r="{rel}"><sheets>'
                   '<sheet name="Synthetic" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr('xl/worksheets/sheet1.xml',f'<worksheet xmlns="{main}"><sheetData>{cells}</sheetData></worksheet>')

if __name__=='__main__':
    make(Path('study-a.xlsx'),7.5)
    make(Path('study-b.xlsx'),8.5)
