tool to automatically download and install the latest ksa version
utilizes https://ksa-archive.net/ to fetch and download new versions
its a rather jank setup so expect it to break

# how to use

installation

```ps
python -m venv .venv
.venv\Scripts\activate.bat
install -r requirements.txt

```

running

```
python ksa_update.py
```

or

```
python ksa_update_and_run.py
```
