"""Create a fresh blinded review copy. Never overwrite reviewer decisions."""
import json
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Alignment,Font,PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as col
from .evidence import facing

ROOT=Path('data/2b')
FILE=ROOT/'phase_2b_validation_review.xlsx'
DECISIONS=['Independently documented relationship','Independently contradicted relationship',
           'Supporting but inconclusive evidence','No independent evidence located',
           'Conflicting evidence','Unresolved']


def create():
    if FILE.exists():
        raise FileExistsError(FILE)
    rows=json.loads((ROOT/'blind.json').read_text())
    leads={x['case']:x for x in json.loads((ROOT/'leads.json').read_text())}
    book=Workbook()
    book.remove(book.active)
    for paired in (False,True):
        sheet=book.create_sheet('Pair review' if paired else 'Project search')
        sheet.sheet_view.showGridLines=False
        sheet.sheet_view.zoomScale=80
        headers=['Case','Status','Reviewer decision','Notes and citations']
        widths=[11,19,43,42]
        for phase in (['I','II'] if paired else ['I']):
            headers.extend([phase+' company',phase+' title',phase+' contract',phase+' start',phase+' topic'])
            widths.extend([31,48,24,16,19])
        headers.extend(['Source','Document / event','Evidence lead','Other explanations'])
        widths.extend([18,23,44,37])
        for c,w in enumerate(widths,1):
            sheet.column_dimensions[col(c)].width=w
        for n,title in enumerate(['DEFENSE FUNDING   /   '+sheet.title.upper(),
          'Start = contract performance date. Record evidence in blue cells. A failed search leaves the outcome open.',
          'Trace the first qualifying follow-on. Log source URLs and dates. Review alternatives before deciding.'],1):
            sheet.merge_cells(start_row=n,start_column=1,end_row=n,end_column=7)
            cell=sheet.cell(n,1,title)
            cell.font=Font(name='Calibri',size=15 if n==1 else 11,bold=n==1,color='FFFFFF')
            cell.fill=PatternFill('solid',fgColor='123451' if n==1 else '166665')
            sheet.row_dimensions[n].height=30 if n==1 else 21
        sheet.append(headers)
        for cell in sheet[4]:
            cell.fill=PatternFill('solid',fgColor='123451')
            cell.font=Font(color='FFFFFF',bold=True)
        sheet.row_dimensions[4].height=24
        for row in rows:
            if ('j Contract' in row)!=paired:
                continue
            values=facing(row,leads.get(row['case'],{}))
            sheet.append([values[0],'Not started',None,None]+values[1:])
            n=sheet.max_row
            sheet.row_dimensions[n].height=max(90,18*(1+max(len(str(x.value or ''))//max(1,int(widths[x.column-1]*.8)) for x in sheet[n])))
            for cell in sheet[n]:
                edit=2<=cell.column<=4
                cell.alignment=Alignment(wrap_text=True,vertical='center')
                cell.font=Font(name='Calibri',size=11,color='135CAC' if edit else '17364C')
                cell.fill=PatternFill('solid',fgColor='E4F1FF' if edit else 'F0F6F7' if n%2 else 'FFFFFF')
                if cell.value:
                    cell.data_type='s'
            source=sheet.cell(n,len(headers)-3)
            if source.value:
                source.hyperlink=source.value
                source.value='Open source'
                source.style='Hyperlink'
        for letter,choices in [('B',['Not started','In progress','Complete']),('C',DECISIONS)]:
            dv=DataValidation(type='list',formula1='"'+','.join(choices)+'"',allow_blank=True,
                              showErrorMessage=True,error='Select a listed option.')
            sheet.add_data_validation(dv)
            dv.add(f'{letter}5:{letter}{sheet.max_row}')
        sheet.freeze_panes='E5'
        sheet.auto_filter.ref=f'A4:{col(len(headers))}{sheet.max_row}'
    book.save(FILE)
    check=load_workbook(FILE)
    assert [s.max_row for s in check]==[14,44]
    assert all(len(s.data_validations.dataValidation)==2 for s in check)
    assert not any(c.data_type=='f' for s in check for row in s for c in row)
    print(FILE.resolve(),sum(bool(c.hyperlink) for s in check for row in s for c in row))


if __name__=='__main__':
    create()
