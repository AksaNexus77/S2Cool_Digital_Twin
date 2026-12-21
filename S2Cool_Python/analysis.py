#!/usr/bin/env python
# coding: utf-8

# In[3]:


# analysis.py

def analyze_temperature(temp):

    if temp < 28.8:

        return "Cool", "OFF"

    elif temp < 30:

        return "Comfortable", "LOW"

    elif temp < 33:

        return "Warm", "MEDIUM"

    else:

        return "Hot", "HIGH"


# In[ ]:




