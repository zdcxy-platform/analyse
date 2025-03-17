# analyse
服务数据分析服务


## 打包方法
pyinstaller data_analyse.py  --onefile

## 加密打包
```
rm -rf dist/*
pyarmor gen .
cd dist/
cp -r ../templates/ .
cp -r ../static/ .
cp -r ../data_analyse_jm.spec .
pyinstaller data_analyse_jm.spec
cp dist/data_analyse .

```