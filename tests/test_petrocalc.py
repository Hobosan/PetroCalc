import json
import math
import subprocess
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from petrocalc import convert, hydrostatic, reynolds, mud_properties, pressure_profile
from petrocalc.server import Handler

class Calculations(unittest.TestCase):
    def test_hydrostatic(self):
        actual = hydrostatic(1200,1500)
        self.assertAlmostEqual(actual["pressure_kpa"],17651.97, places=6)
        self.assertAlmostEqual(actual["pressure_psi"],2560.2018, places=2)
        self.assertEqual(hydrostatic(1000,0)["pressure_pa"],0)
    def test_reynolds(self):
        answer = reynolds(1000,1,0.1,0.001)
        self.assertAlmostEqual(answer["velocity_m_s"], 0.1273239545)
        self.assertAlmostEqual(answer["reynolds"],12732.39545, places=4)
        self.assertEqual(answer["regime"],"Turbulent")
        self.assertEqual(reynolds(1000,1,0.1,0.00001)["regime"],"Laminar")
        self.assertEqual(reynolds(1000,1,0.1,0.00025)["regime"],"Transitional")
        self.assertEqual(reynolds(1000,1,0.1,0)["regime"],"No flow")
    def test_mud(self):
        answer = mud_properties(40,25)
        self.assertEqual(answer["plastic_viscosity_cp"],15)
        self.assertEqual(answer["yield_point_lb_100ft2"],10)
        self.assertEqual(answer["apparent_viscosity_cp"],20)
    def test_units(self):
        self.assertAlmostEqual(convert(1,"ft","m"),.3048)
        self.assertAlmostEqual(convert(1,"bbl","US gal"),42)
        self.assertAlmostEqual(convert(1,"cP","Pa·s"),.001)
        self.assertAlmostEqual(convert(10,"ppg","kg/m³"),1198.264273,places=5)
        self.assertAlmostEqual(convert(convert(10,"psi","kPa"),"kPa","psi"),10)
    def test_profile(self):
        p=pressure_profile(1000,100,steps=4)
        self.assertEqual(len(p),5)
        self.assertEqual(p[0],{"depth_m":0,"pressure_kpa":0})
        self.assertAlmostEqual(p[-1]["pressure_kpa"],980.665)
        self.assertTrue(all(a["pressure_kpa"]<=b["pressure_kpa"] for a,b in zip(p,p[1:])))
    def test_invalid(self):
        for fn,args in [(hydrostatic,(-1,100)),(hydrostatic,(1000,-1)),
                        (reynolds,(1000,0,.1,.001)),(reynolds,(1000,1,0,.001)),
                        (mud_properties,(20,25)),(mud_properties,(40,10)),
                        (convert,(1,"m","psi")),(convert,(math.inf,"ft","m")),
                        (pressure_profile,(1000,100,0)),(hydrostatic,(True,0))]:
            with self.subTest(args=args),self.assertRaises(ValueError): fn(*args)
    def test_cli(self):
        result=subprocess.run([sys.executable,"-m","petrocalc","mud","40","25"],check=True,capture_output=True,text=True)
        self.assertEqual(json.loads(result.stdout)["plastic_viscosity_cp"],15)
        bad=subprocess.run([sys.executable,"-m","petrocalc","hydrostatic","-1","100"],capture_output=True)
        self.assertNotEqual(bad.returncode,0)

class Dashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def post(self,route,values):
        with urlopen(Request(self.url+"/api/"+route,data=json.dumps(values).encode(),headers={"Content-Type":"application/json"})) as response:
            return json.load(response)
    def test_dashboard_assets(self):
        for path,token in [("/","PetroCalc"),("/app.js","calculate"),("/style.css","--accent")]:
            with urlopen(self.url+path) as response:self.assertIn(token,response.read().decode())
        with urlopen(self.url+"/api/units") as response:self.assertIn("pressure",json.load(response))
    def test_api(self):
        self.assertAlmostEqual(self.post("hydrostatic",{"density_kg_m3":1000,"tvd_m":100})["pressure_kpa"],980.665)
        self.assertEqual(self.post("mud",{"reading_600":40,"reading_300":25})["yield_point_lb_100ft2"],10)
        self.assertEqual(len(self.post("profile",{"density_kg_m3":1000,"tvd_m":100})),21)
        with self.assertRaises(HTTPError) as exc:self.post("reynolds",{"density_kg_m3":1000,"viscosity_cp":0,"diameter_m":.1,"flow_m3_s":.001})
        self.assertEqual(exc.exception.code,400)
        with self.assertRaises(HTTPError) as exc:urlopen(self.url+"/missing")
        self.assertEqual(exc.exception.code,404)
if __name__=="__main__":unittest.main()
