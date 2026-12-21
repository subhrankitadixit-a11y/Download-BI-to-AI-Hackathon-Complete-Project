"""Simple, transparent monthly trend/seasonal forecasting with holdout error."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error


def forecast(monthly, horizon=3):
    series = pd.Series({pd.Period(x['month'],freq='M'):float(x['revenue']) for x in monthly}).sort_index()
    if len(series)<12:
        return {'available':False,'reason':f'At least 12 recorded months required; found {len(series)}.'}
    series=series.asfreq('M',fill_value=0)
    n=len(series); t=np.arange(n)
    def features(indices):
        indices=np.asarray(indices)
        return np.column_stack([indices, np.sin(2*np.pi*indices/12), np.cos(2*np.pi*indices/12)])
    holdout=min(6,max(3,n//5))
    test_model=Ridge(alpha=10.0).fit(features(t[:-holdout]),series.values[:-holdout])
    validation=np.maximum(0,test_model.predict(features(t[-holdout:])))
    mae=float(mean_absolute_error(series.values[-holdout:],validation))
    model=Ridge(alpha=10.0).fit(features(t),series.values)
    future=np.arange(n,n+horizon)
    preds=np.maximum(0,model.predict(features(future)))
    future_months=[str(series.index[-1]+int(i)) for i in range(1,horizon+1)]
    return {'available':True,'method':'Ridge regression with trend and annual sine/cosine seasonality',
      'history_months':n,'holdout_months':holdout,'holdout_mae':round(mae,2),
      'forecast':[{'month':m,'predicted_revenue':round(float(p),2),
                   'illustrative_lower':round(max(0,float(p)-1.96*mae),2),
                   'illustrative_upper':round(float(p)+1.96*mae,2)} for m,p in zip(future_months,preds)],
      'caution':'Bounds are heuristic (1.96 x holdout MAE), not calibrated statistical confidence intervals. Historical demonstration only.'}
