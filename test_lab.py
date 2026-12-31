import os
os.environ["LAB_DB"]=":memory:"
from fastapi.testclient import TestClient
import app
c=TestClient(app.app)
app.accounts={k:[k,r] for k,r in zip("abcd",["reviewer"]*3+["admin"])}
def post(k,path,body=None):
    return c.post(path,headers={"Authorization":"Bearer "+k},json=body)
def test_flow():
    e=dict(title="Sum",source="Exercise 1",field="Arithmetic",statement="2+3=5")
    assert post("a","/batch",[e,dict(e,statement="2+3=4")]).status_code==422
    assert post("a","/batch",[e]).json()==[1]
    assert c.get("/atlas").json()==[]
    def act(k,a="approve"):
        return post(k,"/entry/1/"+a+"?note=checked")
    assert act("a").status_code==403
    assert act("b").json()["state"]=="submitted"
    assert act("b").status_code==403
    assert act("d","publish").status_code==403
    assert act("c").json()["state"]=="accepted"
    assert c.get("/atlas").json()==[]
    assert act("d","publish").json()["release"]=="v1-1"
    assert act("a","comment").is_success
    assert "by decide" in c.get("/atlas?q=sum").json()[0]["lean"]
if __name__=="__main__": test_flow()
