#!/bin/bash
# Lista as fotos do simulador: tamanho real, nome original e se foi para "Apagados".
sqlite3 -separator ' | ' "$1/Media/PhotoData/Photos.sqlite" "select a.ZTRASHEDSTATE, case a.ZKIND when 1 then 'VIDEO' else 'foto' end, b.ZORIGINALFILESIZE, b.ZORIGINALFILENAME, a.ZFILENAME from ZASSET a join ZADDITIONALASSETATTRIBUTES b on b.ZASSET=a.Z_PK order by 3 desc limit ${2:-20}"
