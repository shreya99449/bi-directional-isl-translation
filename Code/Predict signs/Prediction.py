def pred_main():
    # importing necessary libraries
    import cv2
    import imutils
    import numpy as np
    import os
    from os import path
    import pickle
    import imageio
    from scipy import ndimage
    from scipy.spatial import distance
    import pyttsx3
    import tensorflow as tf
    from tensorflow import keras
    import keras
    from threading import Thread
    from tkinter import messagebox
    import tkinter as tk

    # resolve resource paths relative to this file
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    FILES_DIR = os.path.join(BASE_DIR, "files")
    MODEL_PATH = os.path.join(FILES_DIR, "CNN")
    SIGNS_IMAGE_PATH = os.path.join(FILES_DIR, "signs.png")

    #global variables
    bg=None
    visual_dict={0:'0',1:'1',2:'2',3:'3',4:'4',5:'5',6:'6',7:'7',8:'8',9:'9',10:'a',11:'b',12:'c',13:'d',14:'e',15:'f',16:'g',17:'h',18:'i',19:'j',20:'k',21:'l',22:'m',23:'n',24:'o',25:'p',26:'q',27:'r',
             28:'s',29:'t',30:'u',31:'v',32:'w',33:'x',34:'y',35:'z'}
    aWeight=0.5
    # Try to open camera. Some systems need CAP_DSHOW; also the default index might not be 0.
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        try:
            cam.release()
        except Exception:
            pass
        cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cam.isOpened():
        # Last attempt: try other camera indexes.
        for idx in [1, 2, 3]:
            cam = cv2.VideoCapture(idx)
            if cam.isOpened():
                break

    if not cam.isOpened():
        messagebox.showerror(
            "Camera not available",
            "OpenCV could not open your camera.\n\n"
            "1) Make sure no other app is using the camera.\n"
            "2) Check Windows privacy permissions for Camera.\n"
            "3) If you have a different camera device, try changing the index in Prediction.py (currently 0).",
        )
        return
    #t,r,b,l=100,350,228,478

    # Global Variables
    t,r,b,l=100,350,325,575
    num_frames=0
    cur_mode=None
    predict_sign=None
    count=0
    shape=180
    result_list=[]
    words_list=[]
    prev_sign=None
    count_same_sign=0
    frames_since_last_sign=0  # track pause for auto-spacing
    PAUSE_THRESHOLD=100  # frames to wait before auto-adding space (adjust as needed)
    
    # Common words for autocomplete suggestions.
    # Keep them SHORT so all options are visible on screen.
    common_words = [
        # A
        'a', 'all', 'and', 'are', 'again', 'away',
        # B
        'be', 'busy', 'back', 'bye', 'bad', 'best',
        # C
        'can', 'come', 'cool', 'call', 'care', 'check',
        # D
        'do', 'did', 'done', 'dont', 'dear', 'down',
        # E
        'eat', 'easy', 'else', 'end', 'ever', 'enjoy',
        # F
        'fine', 'food', 'friend', 'family', 'fun', 'for',
        # G
        'go', 'good', 'great', 'give', 'gone', 'game',
        # H
        'hi', 'hello', 'hey', 'how', 'here', 'help',
        # I
        'i', 'i am', 'i am fine', 'i am ok', 'i know', 'i feel',
        # J
        'job', 'just', 'joke', 'join', 'joy', 'journey',
        # K
        'keep', 'kind', 'know', 'kept', 'knew', 'kid',
        # L
        'love', 'like', 'life', 'long', 'look', 'let',
        # M
        'me', 'my', 'more', 'much', 'made', 'meet',
        # N
        'no', 'not', 'name', 'need', 'nice', 'next',
        # O
        'ok', 'okay', 'on', 'only', 'one', 'open',
        # P
        'please', 'play', 'put', 'pick', 'peace', 'phone',
        # Q
        'quick', 'quiet', 'quite', 'question', 'quit', 'queue',
        # R
        'right', 'read', 'really', 'rest', 'ready', 'reply',
        # S
        'sorry', 'see', 'soon', 'sleep', 'safe', 'smile',
        # T
        'thanks', 'thank', 'take', 'talk', 'today', 'tomorrow',
        # U
        'up', 'us', 'use', 'under', 'until', 'usual',
        # V
        'very', 'visit', 'voice', 'video', 'value', 'view',
        # W
        'we', 'what', 'when', 'where', 'who', 'wait',
        # X
        'xray', 'xmas', 'xtra', 'xoxo',
        # Y
        'yes', 'you', 'your', 'yours', 'yeah', 'yet',
        # Z
        'zero', 'zone', 'zoom', 'zoo'
    ]
    suggestions = []  # current word suggestions

    # choose processing method
    # 1: background subtraction (default)
    # 2: HSV-based skin segmentation
    method = 1

    # load CNN model
    if not os.path.exists(MODEL_PATH):
        messagebox.showerror("Missing model", f"Model file not found at:\n{MODEL_PATH}\n\n"
                                              f"Please download the 'files' folder from the original repository "
                                              f"and place it in the same directory as Prediction.py.")
        return
    if not os.path.exists(SIGNS_IMAGE_PATH):
        messagebox.showerror(
            "Missing signs image",
            f"Signs preview image not found at:\n{SIGNS_IMAGE_PATH}\n\n"
            "Please download the 'files' folder from the original repository "
            "and place it in the same directory as Prediction.py.",
        )
        return
    with open(MODEL_PATH, 'rb') as infile:
        cnn = pickle.load(infile)

    bg=None
    count=0

    #To find the running average over the background
    def run_avg(image,aweight):
        nonlocal bg #initialize the background
        if bg is None:
            bg=image.copy().astype("float")
            return
        cv2.accumulateWeighted(image,bg,aweight)

    #Segment the egion of hand
    def extract_hand(image,threshold=25):
        nonlocal bg
        diff=cv2.absdiff(bg.astype("uint8"),image)
        thresh=cv2.threshold(diff,threshold,255,cv2.THRESH_BINARY)[1]
        (_,cnts,_)=cv2.findContours(thresh,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)

        if(len(cnts)==0):
            return
        else:
            max_cont=max(cnts,key=cv2.contourArea)
            return (thresh,max_cont)

    # output the recognized sign in form of speech
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 100)
        voices = engine.getProperty("voices")
        if len(voices) > 1:
            engine.setProperty("voice", voices[1].id)
    except Exception as e:
        engine = None

    def say_sign(sign):
        if engine is None:
            return
        while engine._inLoop:
            pass
        engine.say(sign)
        engine.runAndWait()

    def get_word_suggestions(prefix, max_suggestions=6):
        """Get word/phrase suggestions based on prefix.

        Suggestions are prioritised by:
        1) prefix match (case-insensitive)
        2) shorter length first
        3) then alphabetically
        """
        if not prefix:
            return []
        prefix_lower = prefix.lower()
        # strict prefix match on full phrase/word
        matches = [word for word in common_words if word.lower().startswith(prefix_lower)]
        matches.sort(key=lambda x: (len(x), x.lower()))
        return matches[:max_suggestions]

    def get_current_word():
        """Get the current word being typed (everything after last space)"""
        if not words_list:
            return ''
        # Find the last space
        text = ''.join(words_list)
        last_space_idx = text.rfind(' ')
        if last_space_idx == -1:
            return text
        return text[last_space_idx + 1:]

    def replace_current_word(new_word):
        """Replace the current word with a new word"""
        if not words_list:
            words_list.extend(list(new_word))
            return
        text = ''.join(words_list)
        last_space_idx = text.rfind(' ')
        if last_space_idx == -1:
            words_list.clear()
            words_list.extend(list(new_word))
        else:
            # Keep everything up to and including the last space, then add new word
            words_list.clear()
            words_list.extend(list(text[:last_space_idx + 1] + new_word))

    def n(x):
        pass

    if method == 2:
        cv2.namedWindow('Tracking', cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Tracking", 640, 480)
        cv2.createTrackbar("LH", "Tracking", 0, 255, n)
        cv2.createTrackbar("LS", "Tracking", 0, 255, n)
        cv2.createTrackbar("LV", "Tracking", 0, 255, n)
        cv2.createTrackbar("UH", "Tracking", 255, 255, n)
        cv2.createTrackbar("US", "Tracking", 32, 255, n)
        cv2.createTrackbar("UV", "Tracking", 255, 255, n)

    while(cam.isOpened()):
        _,frame=cam.read(cv2.CAP_DSHOW)
        if frame is not None:
            orig_signs = cv2.imread(SIGNS_IMAGE_PATH)
            if orig_signs is not None:
                signs = cv2.resize(orig_signs, (600, 600))
                cv2.imshow("Signs", signs)
            frame=imutils.resize(frame,width=700)
            frame=cv2.flip(frame,1)
            clone=frame.copy()

            # height,width=frame.shape[:2]
            roi=frame[t:b,r:l]

            if method==1:
                gray=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY)
                gray=cv2.GaussianBlur(gray,(7,7),0)

                if(num_frames<30):
                    run_avg(gray,aWeight)
                    cv2.putText(clone, "Keep the Camera still.", (10, 100), cv2.FONT_HERSHEY_COMPLEX, 0.8, (0, 0, 0))
                    frames_since_last_sign += 1  # increment during calibration
                else:
                    cv2.putText(clone, "Press esc to exit.", (10, 200), cv2.FONT_HERSHEY_COMPLEX, 0.5, (0, 0, 0))
                    cv2.putText(clone, "Keep the Camera still.", (10, 50), cv2.FONT_HERSHEY_COMPLEX, 0.8, (0, 0, 0))
                    cv2.putText(clone, "Put your hand in the rectangle", (10, 100), cv2.FONT_HERSHEY_COMPLEX, 0.5,(0, 0, 0))
                    cv2.putText(clone, "Pause between words for auto-spacing", (10, 150), cv2.FONT_HERSHEY_COMPLEX, 0.5,(0, 0, 0))
                    hand=extract_hand(gray)
                    if hand is not None:
                        thresh,max_cont=hand
                        mask=cv2.drawContours(clone,[max_cont+(r,t)],-1, (0, 0, 255))
                        cv2.imshow("Threshold",thresh)
                        mask=np.zeros(thresh.shape,dtype="uint8")
                        cv2.drawContours(mask,[max_cont],-1,255,-1)
                        mask = cv2.medianBlur(mask, 5)
                        mask = cv2.addWeighted(mask, 0.5, mask, 0.5, 0.0)
                        kernel = np.ones((5, 5), np.uint8)
                        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
                        res=cv2.bitwise_and(roi,roi,mask=mask)
                        res=cv2.cvtColor(res,cv2.COLOR_BGR2GRAY)

                        #---- Apply automatic Canny edge detection using the computed median----

                        high_thresh, thresh_im = cv2.threshold(res, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                        lowThresh = 0.5 * high_thresh
                        #res=cv2.Canny(res,lowThresh,high_thresh)

                        #cv2.imshow("Segmented",res)
                        hand=cv2.bitwise_and(gray,gray,mask=thresh)
                        cv2.imshow("Hand",hand)
                        res = cv2.Canny(hand, lowThresh, high_thresh)

                        # Bag of Visual Words
                        '''surf = cv2.xfeatures2d.SURF_create()
                        kp, desc = surf.detectAndCompute(res, None)
                        #print("Surf features extracted!")
                        features = cv2.drawKeypoints(res, kp, None)
                        cv2.imshow("Surf Features",features)

                        if desc is not None:
                            visual_words=kmeans.predict(desc)
                            hist = np.array(np.bincount(visual_words,minlength=shape))
                            hist=hist.reshape(1,-1)
                            sign = svm.predict(hist)
                            # output=visual_dict[sign[0]]
                            cv2.putText(clone,output, (10, 300), cv2.FONT_HERSHEY_COMPLEX, 2, (0, 0, 0))'''

                        # CNN Model
                        if res is not None and cv2.contourArea(max_cont) > 1000:
                            final_res = cv2.resize(res, (100, 100))
                            final_res = np.array(final_res)
                            final_res = final_res.reshape((-1, 100, 100, 1))
                            final_res.astype('float32')
                            final_res = final_res / 255.0
                            output = cnn.predict(final_res)
                            prob = np.amax(output)
                            sign = np.argmax(output)
                            final_sign = visual_dict[sign]
                            cv2.putText(clone, 'Sign ' + str(final_sign), (10, 200), cv2.FONT_HERSHEY_COMPLEX, 2,
                                        (0, 0, 255))

                            # print(count)
                            count += 1
                            if (count > 10 and count <= 50):
                                if (prob * 100 > 95):
                                    result_list.append(final_sign)
                                    # print(sign, prob)
                            elif (count > 50):
                                count = 0
                                if len(result_list):
                                    predict_sign = (max(set(result_list), key=result_list.count))
                                    result_list = []
                                    if prev_sign is not None:
                                        if prev_sign != predict_sign:
                                            # reset pause counter when new sign detected
                                            frames_since_last_sign = 0
                                            # just add the letter (auto-space already handled if pause occurred)
                                            words_list.append(str(predict_sign))
                                            Thread(target=say_sign, args=(predict_sign,)).start()
                                    else:
                                        frames_since_last_sign = 0
                                        words_list.append(str(predict_sign))
                                        Thread(target=say_sign, args=(predict_sign,)).start()
                                        # prev_sign=predict_sign
                                    prev_sign = predict_sign
                                # print(words_list)
                                # cv2.putText(clone,'Sign'+str(predict_sign), (100, 300), cv2.FONT_HERSHEY_COMPLEX, 2, (0, 0, 0))
                        else:
                            # no hand detected or sign not recognized - increment pause counter
                            frames_since_last_sign += 1
                    else:
                        # no hand detected - increment pause counter
                        frames_since_last_sign += 1



            elif method==2:
                hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                lh = cv2.getTrackbarPos("LH", "Tracking")
                ls = cv2.getTrackbarPos("LS", "Tracking")
                lv = cv2.getTrackbarPos("LV", "Tracking")
                uh = cv2.getTrackbarPos("UH", "Tracking")
                us = cv2.getTrackbarPos("US", "Tracking")
                uv = cv2.getTrackbarPos("UV", "Tracking")

                cv2.putText(clone, "Put your hand in the rectangle", (10, 50), cv2.FONT_HERSHEY_COMPLEX, 0.5, (0, 0, 0))
                cv2.putText(clone, "Adjust the values using trackbar", (10, 100), cv2.FONT_HERSHEY_COMPLEX, 0.5,(0, 0, 0))
                cv2.putText(clone, "Press the key of the sample", (10, 150), cv2.FONT_HERSHEY_COMPLEX, 0.5, (0, 0, 0))
                cv2.putText(clone, "Press esc to exit.", (10, 200), cv2.FONT_HERSHEY_COMPLEX, 0.5, (0, 0, 0))

                l_b = np.array([lh, ls, lv])
                u_b = np.array([uh, us, uv])

                mask = cv2.inRange(hsv, l_b, u_b)
                mask = cv2.bitwise_not(mask)
                res = cv2.bitwise_and(roi, roi, mask=mask)
                res = cv2.cvtColor(res, cv2.COLOR_BGR2GRAY)

                (_, cnts, _) = cv2.findContours(res, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                if len(cnts)>0:
                    max_cont = max(cnts, key=cv2.contourArea)
                    if max_cont is not None:
                        mask = cv2.drawContours(res, [max_cont + (r, t)], -1, (0, 0, 255))
                        cv2.imshow("Threshold", mask)
                        mask = np.zeros(res.shape, dtype="uint8")
                        cv2.drawContours(mask, [max_cont], -1, 255, -1)
                        res = cv2.bitwise_and(res, res, mask=mask)
                        cv2.imshow('mask', mask)

                        high_thresh, thresh_im = cv2.threshold(res, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                        lowThresh = 0.5 * high_thresh
                        res = cv2.Canny(res, lowThresh, high_thresh)

                        # CNN Model
                        if res is not None and cv2.contourArea(max_cont) > 1000:
                            final_res = cv2.resize(res, (100, 100))
                            final_res = np.array(final_res)
                            final_res = final_res.reshape((-1, 100, 100, 1))
                            final_res.astype('float32')
                            final_res = final_res / 255.0
                            output = cnn.predict(final_res)
                            prob = np.amax(output)
                            sign = np.argmax(output)
                            final_sign = visual_dict[sign]
                            cv2.putText(clone, 'Sign ' + str(final_sign), (10, 200), cv2.FONT_HERSHEY_COMPLEX, 2,
                                        (0, 0, 255))

                            # print(count)
                            count += 1
                            if (count > 10 and count <= 50):
                                if (prob * 100 > 95):
                                    result_list.append(final_sign)
                                    # print(sign, prob)
                            elif (count > 50):
                                count = 0
                                if len(result_list):
                                    predict_sign = (max(set(result_list), key=result_list.count))
                                    result_list = []
                                    if prev_sign is not None:
                                        if prev_sign != predict_sign:
                                            # reset pause counter when new sign detected
                                            frames_since_last_sign = 0
                                            # just add the letter (auto-space already handled if pause occurred)
                                            words_list.append(str(predict_sign))
                                            Thread(target=say_sign, args=(predict_sign,)).start()
                                    else:
                                        frames_since_last_sign = 0
                                        words_list.append(str(predict_sign))
                                        Thread(target=say_sign, args=(predict_sign,)).start()
                                        # prev_sign=predict_sign
                                    prev_sign = predict_sign
                                # print(words_list)
                                # cv2.putText(clone,'Sign'+str(predict_sign), (100, 300), cv2.FONT_HERSHEY_COMPLEX, 2, (0, 0, 0))
                        else:
                            # no hand detected or sign not recognized - increment pause counter
                            frames_since_last_sign += 1
                    else:
                        # max_cont is None - increment pause counter
                        frames_since_last_sign += 1
                else:
                    # no contours detected - increment pause counter
                    frames_since_last_sign += 1
            # auto-add space after pause (for both methods)
            if frames_since_last_sign > PAUSE_THRESHOLD and words_list:
                if words_list[-1] != ' ':
                    words_list.append(' ')
                frames_since_last_sign = 0  # reset to avoid multiple spaces

            # show accumulated text at bottom of the frame
            if words_list:
                text = ''.join(words_list)
            else:
                text = ''
            cv2.putText(clone, 'Text: ' + text, (10, 360), cv2.FONT_HERSHEY_COMPLEX, 0.7, (255, 0, 0), 2)
            
            # Get and display word suggestions
            current_word = get_current_word()
            if current_word:
                suggestions = get_word_suggestions(current_word)
                if suggestions:
                    # keep labels short so all fit on screen
                    shown = []
                    for i, word in enumerate(suggestions):
                        label = word
                        if len(label) > 10:
                            label = label[:10] + "…"
                        shown.append(f"{i+1}.{label}")
                    suggestions_text = ' | '.join(shown)
                    cv2.putText(clone, 'Suggestions: ' + suggestions_text, (10, 330), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            
            cv2.putText(clone, 'Controls: SPACE=add space | B=backspace | C=clear | S=speak | 1-9=select suggestion', (10, 390), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (100, 100, 100), 1)

            cv2.rectangle(clone, (l, t), (r, b), (0, 255, 0), 2)
            num_frames += 1
            cv2.imshow("Video Feed", clone)

        else:
            messagebox.showerror("error","Can't grab frame")
            break

        k=cv2.waitKey(1)& 0xFF
        if k==27:  # ESC: exit
            break
        elif k==ord(' '):  # SPACE: add word separator
            if words_list and words_list[-1] != ' ':
                words_list.append(' ')
        elif k==ord('b') or k==8:  # B or Backspace: delete last character
            if words_list:
                words_list.pop()
        elif k==ord('c'):  # C: clear text
            words_list.clear()
        elif k==ord('s'):  # S: speak full text
            if words_list:
                Thread(target=say_sign, args=(''.join(words_list),)).start()
        elif ord('1') <= k <= ord('9'):  # Number keys 1-9: select suggestion
            current_word = get_current_word()
            if current_word:
                suggestions = get_word_suggestions(current_word)
                suggestion_idx = k - ord('1')  # 0-8 for keys 1-9
                if 0 <= suggestion_idx < len(suggestions):
                    replace_current_word(suggestions[suggestion_idx])
                    words_list.append(' ')  # Add space after selected word


    cam.release()
    cv2.destroyAllWindows()

#pred_main()