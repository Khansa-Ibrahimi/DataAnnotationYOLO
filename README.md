# Data Annotation to YOLO Format Conversion

This project demonstrates a **data annotation pipeline** using [Label Studio](https://labelstud.io/) and Python.  
It converts bounding box annotations into **YOLO format** for use in object detection training.

## **Pipeline Steps**
1. **Backup images** (optional)
2. **Convert Label Studio JSON → CSV** 
3. **Convert CSV → YOLO text files**
4. **Validate YOLO labels** (check missing/empty files & invalid class IDs)


## **Installation**
git clone repo-url  
cd Week2_Mini_Project  
pip install -r requirements.txt  

## **How to run and output**
python main.py  

Outputs YOLO label files inside datasets/labels/.  
Runs validation to check for missing/empty files and invalid class IDs.  

## **Dependencies**
Python 3.8+  
pandas  
json  
shutil  
os  

## **Disclaimer**
This is an educational project created while learning data annotation and YOLO format conversion.
It is not intended for production use.

