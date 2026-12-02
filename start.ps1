param(
 [ValidateSet(1,2,3,5,6,7,9,10,11)][int]$Practice=11,
 [ValidateSet('site','main','snake','fridge','admin')][string]$Mode='site',
 [int]$Port=8000
)
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:TOURISM_DEBUG='1'
$root=$PSScriptRoot
$python=Join-Path $root '.venv\Scripts\python.exe'
$uv=Get-Command uv -ErrorAction SilentlyContinue
$uvPath=if($uv){$uv.Source}else{Join-Path $env:USERPROFILE '.local\bin\uv.exe'}
Set-Location -LiteralPath $root
if(-not (Test-Path -LiteralPath $python)){
 if(Test-Path -LiteralPath $uvPath){& $uvPath venv --python 3.14 .venv}
 elseif(Get-Command py -ErrorAction SilentlyContinue){& py -3 -m venv .venv}
 elseif(Get-Command python -ErrorAction SilentlyContinue){& python -m venv .venv}
 else{throw 'Install Python 3.12+ or uv.'}
 if($LASTEXITCODE -ne 0){throw 'Could not create virtual environment.'}
}
if(Test-Path -LiteralPath $uvPath){& $uvPath pip install --python $python -r (Join-Path $root 'requirements.txt')}
else{& $python -m pip install -r (Join-Path $root 'requirements.txt')}
if($LASTEXITCODE -ne 0){throw 'Dependency installation failed.'}
$code=if($Practice -eq 11){$root}else{Join-Path (Split-Path $root -Parent) ('ПР'+$Practice+'\Код')}
if(-not (Test-Path -LiteralPath $code)){throw 'Use the full local practices bundle or checkout the Git tag of the required stage.'}
Set-Location -LiteralPath $code
if($Mode -eq 'snake'){& $python -m workshop.snake;exit}
if($Mode -eq 'fridge'){& $python -m workshop.fridge;exit}
if($Practice -lt 5 -or $Mode -eq 'main'){& $python main.py;exit}
if($Practice -ge 9){
 $fresh=-not (Test-Path -LiteralPath 'db.sqlite3')
 & $python manage.py migrate --noinput
 if($LASTEXITCODE -ne 0){throw 'Migrations failed.'}
 if($fresh){
  if(-not (Test-Path -LiteralPath 'data\tourism.sqlite')){
   & $python -m db.import_json
   if($LASTEXITCODE -ne 0){throw 'Legacy JSON import failed.'}
  }
  & $python manage.py import_pr7
  if($LASTEXITCODE -ne 0){throw 'ORM import failed.'}
 }
}else{
 if($Practice -eq 7 -and -not (Test-Path -LiteralPath 'data\tourism.sqlite')){& $python -m db.import_json}
}
if($Mode -eq 'admin'){& $python manage.py createsuperuser;exit}
& $python manage.py check
if($LASTEXITCODE -ne 0){throw 'Django system check failed.'}
Write-Host "Open http://127.0.0.1:$Port"
Write-Host 'Press Ctrl+C to stop.'
& $python manage.py runserver "127.0.0.1:$Port" --noreload
