"""Splunk HTTP Event Collector (HEC) client — standard library only.

Default mode is SIMULATED: events are logged locally and never sent.
Mode becomes REAL only after a successful test_connection() call in the
current process. No Splunk instance exists in this environment, so REAL
mode has NOT been verified here — see docs/SPLUNK_SETUP.md (referenced in
LIMITATIONS.md) for what remains to test on a real Splunk trial.
"""

import json
import os
import ssl
import urllib.error
import urllib.request

DEFAULT_URL = "https://localhost:8088"
DEFAULT_INDEX = "ent_sec"


class SplunkHECClient:
    def __init__(self, url=None, token=None, verify_ssl=False,
                 index=DEFAULT_INDEX):
        self.url = (url or os.environ.get("SPLUNK_HEC_URL",
                                          DEFAULT_URL)).rstrip("/")
        self.token = token or os.environ.get("SPLUNK_HEC_TOKEN", "")
        self.verify_ssl = verify_ssl or \
            os.environ.get("SPLUNK_VERIFY_SSL", "false").lower() == "true"
        self.index = os.environ.get("SPLUNK_HEC_INDEX", index)
        self._real = False

    @property
    def mode(self):
        return "REAL" if self._real else "SIMULATED"

    def _context(self):
        if self.verify_ssl:
            return None
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx

    def _post(self, payload):
        if not self.token:
            return False, "no HEC token configured"
        req = urllib.request.Request(
            f"{self.url}/services/collector/event",
            data=json.dumps(payload).encode(),
            headers={"Authorization": f"Splunk {self.token}",
                     "Content-Type": "application/json"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=10,
                                        context=self._context()) as resp:
                body = json.loads(resp.read() or b"{}")
                return resp.status in (200, 201) and body.get("text") == "Success", \
                    body.get("text", f"HTTP {resp.status}")
        except urllib.error.HTTPError as e:
            return False, f"HTTP {e.code}"
        except urllib.error.URLError as e:
            return False, f"connection failed: {e.reason}"
        except Exception as e:  # noqa: BLE001 - surface any failure plainly
            return False, str(e)

    def test_connection(self):
        """Send a test event; only on success does mode become REAL."""
        ok, msg = self._post({"index": self.index,
                              "sourcetype": "ent:event",
                              "event": {"event_type": "hec_test",
                                        "message": "EnterpriseGuard HEC test"}})
        if ok:
            self._real = True
        return ok, msg

    def send_event(self, event, sourcetype="ent:event"):
        """Send one event. Returns (sent_bool, message). Simulated when
        not REAL: returns (False, 'simulated') and never touches the network
        unless a token is configured and test_connection() succeeded."""
        if not self._real:
            return False, "simulated — no live Splunk connection"
        payload = {"index": self.index, "sourcetype": sourcetype,
                   "event": event}
        return self._post(payload)

    def send_vendor_incident(self, vendor_id, severity, summary):
        return self.send_event(
            {"event_type": "vendor_incident", "vendor_id": vendor_id,
             "severity": severity, "summary": summary},
            sourcetype="ent:vendor")

    def send_control_failure(self, control_id, framework_ref, summary):
        return self.send_event(
            {"event_type": "control_failure", "control_id": control_id,
             "framework_ref": framework_ref, "summary": summary},
            sourcetype="ent:event")

    def get_status(self):
        return {"mode": self.mode, "hec_url": self.url,
                "index": self.index,
                "token_configured": bool(self.token)}
