for n in ('yuz_ciftci','yuz_kadin','yuz_yasli'):      # the largest piece only, and shoulders that fade out at the sheet's cut
    p=f'{O}/{n}.png'; a=cv2.imread(p,-1); k,l,st,_=cv2.connectedComponentsWithStats((a[...,3]>90).astype(np.uint8)); b=1+st[1:,4].argmax(); near=cv2.dilate((l==b).astype(np.uint8),np.ones((5,5))); x,y,w,h,_=st[b]; al=a[...,3].astype(np.float32)*near
    hh,ww=al.shape; X=np.arange(ww)[None,:]; f=np.clip(np.minimum(X-x,x+w-1-X)/70,0,1)**.8; r=np.clip((np.arange(hh)[:,None]-hh*.50)/(hh*.10),0,1); a[...,3]=al*(1-r*(1-f)); cv2.imwrite(p,a)
