"""Where things live. Heavy working files (downloads, light calculations) go in work/, which git ignores."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; WORK=(os.environ.get('MAMIE_WORK') or ROOT+'work').rstrip('/')+'/'; os.makedirs(WORK,exist_ok=True)
