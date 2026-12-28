"""Regression test for checker/quick_check.py against the eval apps.

Run from the repository root:  python3 -m unittest discover tests
It checks that every planted mechanical defect is still detected (recall) and that the clean
parts of the apps stay quiet (precision), so rule changes can't silently break detection.
"""
import collections
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECKER = os.path.join(ROOT, "checker")
EVALS = os.path.join(ROOT, "evals")
sys.path.insert(0, CHECKER)

import quick_check  # noqa: E402


def check(case):
    _, findings = quick_check.run_checks(os.path.join(EVALS, case, "files"))
    return findings


def rules(findings, severity=None):
    return collections.Counter(f["rule"] for f in findings if severity in (None, f["severity"]))


def at(findings, rule, filename):
    return [f for f in findings if f["rule"] == rule and f["file"].endswith(filename)]


class QuickCheckTest(unittest.TestCase):
    def test_order_service_planted_errors(self):
        f = check("full-audit-order-service")
        errors = rules(f, "error")
        for rule in ("QC03", "QC04", "QC05", "QC08", "QC09", "QC10", "QC15"):
            self.assertIn(rule, errors, rule)
        self.assertTrue(at(f, "QC10", "OrderController.java")[0]["message"].startswith("@PathVariable 'id'"))
        self.assertTrue(at(f, "QC05", "CreateOrderRequest.java"))
        self.assertTrue(at(f, "QC06", "OrderItemRequest.java"))
        self.assertTrue(at(f, "QC13", "OrderController.java"))  # GET .../cancel
        # the correct refund and status endpoints raise nothing about validation
        self.assertFalse([x for x in f if x["rule"] == "QC03" and "refund" in (x["endpoint"] or "")])

    def test_boot2_jakarta_namespace(self):
        f = check("project-rules-boot2-catalog")
        self.assertEqual([x["file"].split("/")[-1] for x in f if x["rule"] == "QC02"], ["ProductRequest.java"])
        self.assertNotIn("QC03", rules(f))  # @Valid is present; the problem is the namespace

    def test_verbs_service(self):
        f = check("http-verbs-user-service")
        self.assertEqual(rules(f, "error"), collections.Counter({"QC03": 1}))  # PATCH body without @Valid
        self.assertIn("QC12", rules(f))  # DELETE with @RequestBody
        self.assertTrue([x for x in f if x["rule"] == "QC13" and "/delete" in x["endpoint"]])

    def test_boot4_error_dispatch_and_bcrypt(self):
        f = check("boot4-jwt-error-dispatch")
        self.assertIn("QC18", rules(f, "error"))
        self.assertEqual([x["file"].split("/")[-1] for x in f if x["rule"] == "QC17"], ["RegisterRequest.java"])
        self.assertTrue(at(f, "QC16", "NoteService.java"))
        self.assertNotIn("QC02", rules(f))  # Boot 4 + jakarta is correct

    def test_loan_primitives(self):
        f = check("double-accept-transfers")
        self.assertEqual(len(at(f, "QC07", "LoanRequest.java")), 2)
        self.assertNotIn("QC13", rules(f))  # 'transfer-offers' is a resource name, not an action
        self.assertEqual(rules(f, "error"), collections.Counter())

    def test_clean_app_is_quiet(self):
        # The ownership bugs in this app are semantic; there is nothing mechanical to flag.
        self.assertEqual(check("managed-club-ownership"), [])
        # Same for method security: self-invocation and unscoped lookups need the review.
        self.assertEqual(check("clinic-method-security"), [])

    def test_warehouse_leftover_javax_and_pattern_bound(self):
        f = check("warehouse-readonly-traps")
        self.assertEqual([x["file"].split("/")[-1] for x in f if x["rule"] == "QC02"], ["StockReceiptRequest.java"])
        # currency is @Pattern("[A-Z]{3}") into VARCHAR(3): the pattern bounds the length
        self.assertNotIn("QC20", rules(f))

    def test_spring5_webflux_dates_and_functional_routes(self):
        f = check("webflux-boot27-catalog")
        self.assertEqual(len(at(f, "QC14", "ProductController.java")), 2)
        self.assertTrue(all(x["severity"] == "warning" for x in at(f, "QC14", "ProductController.java")))
        self.assertTrue(at(f, "QC24", "CategoryHandler.java"))

    def test_cascade_into_shared_rows(self):
        f = check("recipes-shared-cascade")
        flagged = sorted(x["file"].split("/")[-1] for x in f if x["rule"] == "QC30")
        self.assertEqual(flagged, ["Cookbook.java", "Recipe.java"])  # not Author.recipes (a composition)
        self.assertTrue(all(x["severity"] == "error" for x in f if x["rule"] == "QC30"))
        # no other test app maps a cascade removal onto shared rows
        for case in sorted(os.listdir(EVALS)):
            if case != "recipes-shared-cascade" and os.path.isdir(os.path.join(EVALS, case, "files")):
                self.assertNotIn("QC30", rules(check(case)), case)

    def test_cascade_rule_reads_kotlin_and_remove(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = os.path.join(tmp, "src", "main", "kotlin", "x")
            os.makedirs(pkg)
            with open(os.path.join(tmp, "build.gradle.kts"), "w") as fh:
                fh.write('plugins { id("org.springframework.boot") version "3.3.5" }\n')
            with open(os.path.join(pkg, "Book.kt"), "w") as fh:
                fh.write("package x\n\nimport jakarta.persistence.*\n\n@Entity\nclass Book(\n"
                         "    @Id val id: Long = 0,\n"
                         "    @ManyToOne(cascade = [CascadeType.PERSIST, CascadeType.REMOVE]) val genre: Genre,\n"
                         "    @ManyToOne(cascade = [CascadeType.PERSIST]) val shelf: Shelf,\n)\n")
            _, findings = quick_check.run_checks(tmp)
        qc30 = [x for x in findings if x["rule"] == "QC30"]
        self.assertEqual(len(qc30), 1)
        self.assertIn("Book.genre", qc30[0]["message"])
        self.assertEqual(qc30[0]["severity"], "warning")  # nothing deletes a Book yet

    def test_pattern_max_length(self):
        m = quick_check.pattern_max_length
        self.assertEqual(m("[A-Z]{3}"), 3)
        self.assertEqual(m(r"\d{4,6}"), 6)
        self.assertEqual(m("(EUR|USD|GBPX)"), 4)
        self.assertEqual(m("^[a-z]{2}-[A-Z]{2}$"), 5)
        self.assertEqual(m("(?:ab|cde)?x"), 4)
        for unbounded in ("[A-Z]+", ".*", "[a-z]{3,}", "a(b"):
            self.assertIsNone(m(unbounded), unbounded)

    def test_skip_and_only(self):
        root = os.path.join(EVALS, "full-audit-order-service", "files")
        _, only = quick_check.run_checks(root, only={"QC10"})
        self.assertEqual(set(rules(only)), {"QC10"})
        _, skipped = quick_check.run_checks(root, skip={"QC16"})
        self.assertNotIn("QC16", rules(skipped))


class KotlinAndWebFluxTest(unittest.TestCase):
    def test_kotlin_books(self):
        f = check("kotlin-books-api")
        self.assertEqual(rules(f, "error"), collections.Counter({"QC19": 2, "QC03": 1, "QC08": 1, "QC10": 1}))
        qc19 = sorted(x["message"].split("property ")[1].split(" ")[0] for x in f if x["rule"] == "QC19")
        self.assertEqual(qc19, ["CreateBookRequest.isbn", "CreateBookRequest.title"])  # not the @field: ones
        self.assertIn("Int?", at(f, "QC08", "BookController.kt")[0]["fix"])
        self.assertIn("NullPointerException", at(f, "QC16", "BookService.kt")[0]["message"])
        self.assertTrue([x for x in f if x["rule"] == "QC13" and "/reserve" in x["endpoint"]])

    def test_webflux_shop(self):
        f = check("webflux-shop-api")
        # No QC24: on Spring 6 (Boot 3.3) global @RestControllerAdvice also handles functional routes.
        self.assertEqual(set(rules(f)), {"QC21", "QC22", "QC23"})
        self.assertTrue(at(f, "QC21", "StockHandler.java"))       # bodyToMono without a Validator
        self.assertTrue(at(f, "QC22", "ProductController.java"))  # block() on the event loop
        self.assertIn("→ get", at(f, "QC23", "ProductController.java")[0]["endpoint"])  # not /price (switchIfEmpty)

    def test_advice_and_functional_routes_depend_on_version_and_scope(self):
        import shutil
        import tempfile
        src = os.path.join(EVALS, "webflux-shop-api", "files")
        advice = os.path.join("src", "main", "java", "com", "example", "shop", "common", "ApiExceptionHandler.java")
        for change, label in ((("pom.xml", "<version>3.3.5</version>", "<version>2.7.18</version>"), "WebFlux on Spring 5"),
                              ((advice, "@RestControllerAdvice\n",
                                '@RestControllerAdvice(basePackages = "com.example.shop.product")\n'), "scoped advice")):
            with tempfile.TemporaryDirectory() as tmp:
                shutil.copytree(src, tmp, dirs_exist_ok=True)
                path = os.path.join(tmp, change[0])
                with open(path) as fh:
                    text = fh.read()
                self.assertIn(change[1], text)
                with open(path, "w") as fh:
                    fh.write(text.replace(change[1], change[2]))
                _, f = quick_check.run_checks(tmp, only={"QC24"})
                self.assertEqual(len(f), 1, label)
                self.assertIn("NotFoundException", f[0]["message"])

    def test_functional_routes_in_inventory(self):
        import list_endpoints
        root = os.path.join(EVALS, "webflux-shop-api", "files")
        found = []
        for dirpath, _, filenames in os.walk(root):
            for fn in filenames:
                if fn.endswith(".java"):
                    found += list_endpoints.scan_functional(os.path.join(dirpath, fn), root)
        self.assertEqual(sorted((e["method"], e["path"], e["handler"]) for e in found),
                         [("GET", "/api/stock/{sku}", "handler::get"),
                          ("POST", "/api/stock/{sku}/reservations", "handler::reserve")])


class OpenApiDriftTest(unittest.TestCase):
    def test_drifted_spec(self):
        f = check("openapi-drift-orders")
        drift = [x for x in f if x["rule"] in ("QC25", "QC26", "QC27", "QC28", "QC29")]
        by = collections.Counter((x["rule"], x["severity"]) for x in drift)
        self.assertEqual(by, collections.Counter({
            ("QC25", "error"): 1, ("QC25", "suggestion"): 1,     # missing customer-orders op; undocumented DELETE
            ("QC27", "warning"): 1,                              # 201 documented, 200 returned
            ("QC26", "warning"): 2,                              # shippingAddress, status not enforced
            ("QC28", "warning"): 2, ("QC28", "suggestion"): 1,   # orderNumber missing, itemCount type; number extra
            ("QC29", "warning"): 2}))                            # @ApiResponse 204; @Schema required unchecked
        self.assertIn("/v1/customers/{customerId}/orders", [x for x in drift if x["severity"] == "error"][0]["message"])
        # {orderId} vs {id} and the /api prefix must not produce drift for the operations that exist
        self.assertFalse([x for x in drift if x["rule"] == "QC25" and "{orderId}" in x["message"]])

    def test_yaml_reader(self):
        import openapi_spec
        doc = openapi_spec.yaml_load(
            "openapi: 3.0.3\ninfo:\n  title: A  # comment\n  description: |\n    line: one\n    has # hash\n"
            "servers:\n  - url: https://x.test/api/v2\ntags: [a, 'b c']\npaths:\n  /x/{id}:\n    get:\n"
            "      responses:\n        200: {description: ok}\n        '404':\n          description: missing\n")
        self.assertEqual(doc["info"]["title"], "A")
        self.assertEqual(doc["info"]["description"], "line: one\nhas # hash")
        self.assertEqual(doc["tags"], ["a", "b c"])
        self.assertEqual(sorted(map(str, doc["paths"]["/x/{id}"]["get"]["responses"])), ["200", "404"])
        spec = openapi_spec.Spec("x.yaml", ".", doc)
        self.assertEqual(spec.base_path, "/api/v2")
        self.assertEqual(spec.success_codes(doc["paths"]["/x/{id}"]["get"]), [200])


class SchemaLimitsTest(unittest.TestCase):
    """QC20: request limits vs. database columns."""

    def test_wage_copied_into_narrower_column(self):
        f = [x for x in check("double-accept-transfers") if x["rule"] == "QC20"]
        wage = [x for x in f if "MakeOfferRequest.wage" in x["message"]]
        self.assertEqual(len(wage), 1)
        self.assertIn("players.wage NUMERIC(10,2)", wage[0]["message"])  # the narrower of the two wage columns
        self.assertEqual(wage[0]["confidence"], "verify")

    def test_matching_limits_and_lookups_stay_quiet(self):
        # notes: @Size limits equal the VARCHAR columns; LoginRequest only looks values up
        self.assertEqual([x for x in check("boot4-jwt-error-dispatch") if x["rule"] == "QC20"], [])

    def test_migration_history_and_liquibase(self):
        schema = {}
        quick_check.parse_sql_schema(
            "CREATE TABLE IF NOT EXISTS public.users (\n  id UUID PRIMARY KEY,\n  name VARCHAR(50) NOT NULL,\n"
            "  CONSTRAINT uq UNIQUE (name)\n);\n"
            "ALTER TABLE users ADD COLUMN nick varchar(20), ADD COLUMN bio TEXT;\n"
            "ALTER TABLE users ALTER COLUMN name TYPE VARCHAR(80);\n"
            "ALTER TABLE users RENAME COLUMN nick TO handle;\n"
            "-- ALTER TABLE users ADD COLUMN ignored VARCHAR(1);\n"
            "ALTER TABLE accounts ADD balance NUMERIC(12, 2);\n", "V1__x.sql", schema)
        quick_check.parse_liquibase_xml(
            '<changeSet id="1"><createTable tableName="orders"><column name="code" type="varchar(12)"/>'
            '<column name="total" type="DECIMAL(10,2)"/></createTable>'
            '<modifyDataType tableName="orders" columnName="code" newDataType="varchar(16)"/></changeSet>',
            "changelog.xml", schema)
        limits = {k: v[0] for k, v in schema.items()}
        self.assertEqual(limits[("users", "name")], ("varchar", 80))       # ALTER … TYPE wins over CREATE
        self.assertEqual(limits[("users", "handle")], ("varchar", 20))     # renamed column keeps its limit
        self.assertNotIn(("users", "nick"), limits)
        self.assertNotIn(("users", "ignored"), limits)                     # commented out
        self.assertNotIn(("users", "bio"), limits)                         # TEXT has no limit
        self.assertEqual(limits[("accounts", "balance")], ("numeric", 12, 2))
        self.assertEqual(limits[("orders", "code")], ("varchar", 16))
        self.assertEqual(limits[("orders", "total")], ("numeric", 10, 2))


class DiffScopeTest(unittest.TestCase):
    """--diff-base reports only findings in files the branch changed."""

    def test_only_changed_files_are_reported(self):
        import shutil
        import subprocess
        import tempfile
        script = os.path.join(CHECKER, "quick_check.py")
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(os.path.join(EVALS, "full-audit-order-service", "files"), tmp, dirs_exist_ok=True)
            git = ["git", "-C", tmp, "-c", "user.name=t", "-c", "user.email=t@example.com"]
            subprocess.run(git + ["init", "-q", "-b", "main"], check=True)
            subprocess.run(git + ["add", "-A"], check=True)
            subprocess.run(git + ["commit", "-qm", "base"], check=True)
            subprocess.run(git + ["checkout", "-qb", "feature"], check=True)
            new = os.path.join(tmp, "src/main/java/com/acme/orders/dto/NoteRequest.java")
            with open(new, "w") as fh:
                fh.write("package com.acme.orders.dto;\n\nimport jakarta.validation.constraints.NotBlank;\n\n"
                         "public record NoteRequest(@NotBlank Long orderId) {}\n")
            out = subprocess.run([sys.executable, script, tmp, "--diff-base", "main", "--format", "json"],
                                 capture_output=True, text=True, check=True)
            import json
            findings = json.loads(out.stdout)["findings"]
            self.assertEqual([(f["rule"], os.path.basename(f["file"])) for f in findings],
                             [("QC05", "NoteRequest.java")])
            bad = subprocess.run([sys.executable, script, tmp, "--diff-base", "no-such-ref"], capture_output=True)
            self.assertEqual(bad.returncode, 2)


class BaselineTest(unittest.TestCase):
    """--write-baseline records the current findings; --baseline reports only the ones not recorded."""

    SCRIPT = os.path.join(CHECKER, "quick_check.py")

    def run_checker(self, *args, check=True):
        import subprocess
        return subprocess.run([sys.executable, self.SCRIPT, *args], capture_output=True, text=True, check=check)

    def test_only_new_findings_are_reported(self):
        import json
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            app = os.path.join(tmp, "app")
            shutil.copytree(os.path.join(EVALS, "full-audit-order-service", "files"), app)
            base = os.path.join(tmp, "baseline.json")
            out = self.run_checker(app, "--write-baseline", base)
            self.assertIn("20 findings (7 errors", out.stdout)
            with open(base) as fh:
                doc = json.load(fh)
            self.assertEqual(doc["format"], 1)
            self.assertEqual(len(doc["findings"]), 20)
            self.assertFalse([e for e in doc["findings"] if os.path.isabs(e["file"])])

            # code moves: every known finding is still known
            ctrl = os.path.join(app, "src/main/java/com/acme/orders/controller/OrderController.java")
            with open(ctrl) as fh:
                text = fh.read()
            with open(ctrl, "w") as fh:
                fh.write("\n\n\n" + text)
            # a new defect is reported, and fail-on looks only at what is new
            new = os.path.join(app, "src/main/java/com/acme/orders/dto/NoteRequest.java")
            with open(new, "w") as fh:
                fh.write("package com.acme.orders.dto;\n\nimport jakarta.validation.constraints.NotBlank;\n\n"
                         "public record NoteRequest(@NotBlank Long orderId) {}\n")
            out = self.run_checker(app, "--baseline", base, "--format", "json")
            result = json.loads(out.stdout)
            self.assertEqual([(f["rule"], os.path.basename(f["file"])) for f in result["findings"]],
                             [("QC05", "NoteRequest.java")])
            self.assertEqual(result["baseline"], {"file": base, "hidden": 20, "stale": 0})
            self.assertEqual(self.run_checker(app, "--baseline", base, "--fail-on", "error",
                                              check=False).returncode, 1)
            os.remove(new)
            quiet = self.run_checker(app, "--baseline", base, "--fail-on", "error")
            self.assertIn("20 known findings hidden by the baseline.", quiet.stdout)
            md = self.run_checker(app, "--baseline", base, "--format", "markdown").stdout
            self.assertIn("No new findings.", md)
            sarif = json.loads(self.run_checker(app, "--baseline", base, "--format", "sarif").stdout)
            self.assertEqual(sarif["runs"][0]["results"], [])

    def test_unusable_baseline_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = os.path.join(EVALS, "full-audit-order-service", "files")
            missing = self.run_checker(app, "--baseline", os.path.join(tmp, "none.json"), check=False)
            self.assertEqual(missing.returncode, 2)
            other = os.path.join(tmp, "other.json")
            with open(other, "w") as fh:
                fh.write('{"runs": []}')
            wrong = self.run_checker(app, "--baseline", other, check=False)
            self.assertEqual(wrong.returncode, 2)
            self.assertIn("--write-baseline", wrong.stderr)
            both = self.run_checker(app, "--baseline", other, "--write-baseline", other, check=False)
            self.assertEqual(both.returncode, 2)  # argparse: one or the other

    def test_matching(self):
        def finding(rule="QC07", file="src/main/java/x/A.java", line=10, message="m"):
            return {"rule": rule, "name": "n", "severity": "warning", "confidence": "certain", "file": file,
                    "line": line, "endpoint": None, "message": message, "fix": "f"}
        known = collections.Counter([quick_check.baseline_key(finding()), quick_check.baseline_key(finding("QC16"))])
        # a second copy of a known problem in the same file is new; a fixed one is stale
        new, hidden, stale = quick_check.apply_baseline([finding(), finding(line=30)], known, set(quick_check.RULES))
        self.assertEqual(([f["line"] for f in new], hidden, stale), ([30], 1, 1))
        # entries for rules this run doesn't check aren't stale
        self.assertEqual(quick_check.apply_baseline([finding()], known, {"QC07"})[2], 0)
        # line numbers a message quotes from other files don't matter; other numbers do
        q = "VARCHAR(40) in V1__init.sql:{} (orders.note)"
        self.assertEqual(quick_check.baseline_key(finding(message=q.format(12))),
                         quick_check.baseline_key(finding(message=q.format(57))))
        self.assertNotEqual(quick_check.baseline_key(finding(message="max 40")),
                            quick_check.baseline_key(finding(message="max 41")))


class SarifTest(unittest.TestCase):
    """--format sarif: what GitHub code scanning reads."""

    def test_sarif_for_order_service(self):
        root = os.path.join(EVALS, "full-audit-order-service", "files")
        _, findings = quick_check.run_checks(root)
        doc = quick_check.sarif_report(root, findings)
        self.assertEqual(doc["version"], "2.1.0")
        run = doc["runs"][0]
        driver = run["tool"]["driver"]
        self.assertEqual([r["id"] for r in driver["rules"]], sorted(quick_check.RULES))
        results = run["results"]
        self.assertEqual(len(results), len(findings))
        self.assertEqual(sum(r["level"] == "error" for r in results),
                         sum(f["severity"] == "error" for f in findings))
        self.assertEqual({r["level"] for r in results} - {"error", "warning", "note"}, set())
        for r in results:
            self.assertEqual(driver["rules"][r["ruleIndex"]]["id"], r["ruleId"])
            loc = r["locations"][0]["physicalLocation"]
            # relative to the repository root, forward slashes, never absolute
            self.assertTrue(loc["artifactLocation"]["uri"].startswith("evals/full-audit-order-service/files/src/"))
            self.assertGreaterEqual(loc["region"]["startLine"], 1)
            self.assertIn("Fix: ", r["message"]["text"])
        fps = [r["partialFingerprints"]["springApiQuickCheck/v1"] for r in results]
        self.assertEqual(len(set(fps)), len(fps))

    def test_fingerprint_ignores_line_moves(self):
        f = {"rule": "QC07", "name": "primitive-in-request-body", "severity": "warning", "confidence": "certain",
             "file": "src/main/java/x/A.java", "line": 10, "endpoint": None, "message": "m", "fix": "f"}
        fp = lambda line: quick_check.sarif_report(EVALS, [dict(f, line=line)])["runs"][0]["results"][0][
            "partialFingerprints"]["springApiQuickCheck/v1"]  # noqa: E731
        self.assertEqual(fp(10), fp(42))
        two = quick_check.sarif_report(EVALS, [f, dict(f, line=20)])["runs"][0]["results"]
        self.assertNotEqual(two[0]["partialFingerprints"], two[1]["partialFingerprints"])

    def test_version_matches_plugin(self):
        import json
        with open(os.path.join(ROOT, "plugins", "spring-api-validator", ".claude-plugin", "plugin.json")) as fh:
            self.assertEqual(quick_check.VERSION, json.load(fh)["version"])


POM = """<project><parent><groupId>org.springframework.boot</groupId>
<artifactId>spring-boot-starter-parent</artifactId><version>{boot}</version></parent>
<dependencies><dependency><artifactId>spring-boot-starter-web</artifactId></dependency>{extra}</dependencies></project>"""


def scan(files, boot="3.3.5", extra=""):
    """Run the checker on a throwaway project: {relative path under src/main: content}."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "pom.xml"), "w") as fh:
            fh.write(POM.format(boot=boot, extra=extra))
        for rel, text in files.items():
            path = os.path.join(tmp, "src", "main", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(text)
        return quick_check.run_checks(tmp)[1]


def only(findings, rule):
    return [f for f in findings if f["rule"] == rule]


CTRL = "package x;\nimport org.springframework.web.bind.annotation.*;\nimport org.springframework.http.*;\nimport java.util.*;\nimport java.net.URI;\n@RestController\n@RequestMapping(\"/api/things\")\nclass ThingController {{\n{body}\n}}\n"


class RealProjectPatternsTest(unittest.TestCase):
    """QC31–QC35 come from defects confirmed in spring-petclinic-rest and the RealWorld example app."""

    def test_qc31_catch_all_handler(self):
        advice = ("package x;\nimport org.springframework.http.*;\nimport org.springframework.web.bind.annotation.*;\n"
                  "@ControllerAdvice\npublic class Errors {{\n  @ExceptionHandler({exc}.class)\n"
                  "  public ResponseEntity<String> any(Exception e) {{ return new ResponseEntity<>(\"x\", "
                  "HttpStatus.INTERNAL_SERVER_ERROR); }}\n}}\n")
        hit = only(scan({"java/x/Errors.java": advice.format(exc="Exception")}), "QC31")
        self.assertEqual(len(hit), 1)
        self.assertEqual(hit[0]["severity"], "error")
        self.assertIn("malformed or unreadable JSON", hit[0]["message"])
        self.assertFalse(only(scan({"java/x/Errors.java": advice.format(exc="NotFoundException")}), "QC31"))
        extending = advice.format(exc="Exception").replace(
            "public class Errors {", "public class Errors extends ResponseEntityExceptionHandler {")
        self.assertFalse(only(scan({"java/x/Errors.java": extending}), "QC31"))

    def test_qc32_ant_matchers_trailing_slash(self):
        config = ("package x;\nclass Sec {\n void c(HttpSecurity http) throws Exception {\n http.authorizeRequests()\n"
                  "  .antMatchers(HttpMethod.GET, \"/articles/feed\").authenticated()\n"
                  "  .antMatchers(HttpMethod.GET, \"/articles/**\", \"/tags\").permitAll()\n"
                  "  .anyRequest().authenticated();\n }\n}\n")
        hit = only(scan({"java/x/Sec.java": config}, boot="2.6.3"), "QC32")
        self.assertEqual(len(hit), 1)
        self.assertIn('"/articles/feed/"', hit[0]["message"])
        self.assertFalse(only(scan({"java/x/Sec.java": config}, boot="3.3.5"), "QC32"))  # trailing slash off in 6.x
        narrow = config.replace('"/articles/**", ', "")  # nothing broader lets the slash variant through
        self.assertFalse(only(scan({"java/x/Sec.java": narrow}, boot="2.6.3"), "QC32"))

    def test_qc33_location_without_context_path(self):
        body = ('  @PostMapping ResponseEntity<String> create() {\n'
                '    return ResponseEntity.created(URI.create("/api/things/1")).body("x"); }')
        files = {"java/x/ThingController.java": CTRL.format(body=body)}
        hit = only(scan({**files, "resources/application.properties": "server.servlet.context-path=/shop\n"}), "QC33")
        self.assertEqual(len(hit), 1)
        self.assertIn("/shop", hit[0]["message"])
        self.assertFalse(only(scan(files), "QC33"))  # no context path: the bare path is right
        built = body.replace('URI.create("/api/things/1")',
                             'ServletUriComponentsBuilder.fromCurrentRequest().path("/1").build().toUri()')
        self.assertFalse(only(scan({"java/x/ThingController.java": CTRL.format(body=built),
                                    "resources/application.properties": "server.servlet.context-path=/shop\n"}), "QC33"))

    def test_qc34_no_content_with_body(self):
        def body(ret):
            return f'  @PutMapping("/{{id}}") ResponseEntity<String> update() {{ String dto = "x";\n    return {ret}; }}'
        self.assertEqual(len(only(scan({"java/x/ThingController.java": CTRL.format(
            body=body("new ResponseEntity<>(dto, HttpStatus.NO_CONTENT)"))}), "QC34")), 1)
        self.assertEqual(len(only(scan({"java/x/ThingController.java": CTRL.format(
            body=body("ResponseEntity.status(HttpStatus.NO_CONTENT).body(dto)"))}), "QC34")), 1)
        for fine in ("new ResponseEntity<>(HttpStatus.NO_CONTENT)", "new ResponseEntity<>(headers, HttpStatus.NO_CONTENT)",
                     "new ResponseEntity<>(dto, HttpStatus.OK)", "ResponseEntity.noContent().build()"):
            self.assertFalse(only(scan({"java/x/ThingController.java": CTRL.format(body=body(fine))}), "QC34"), fine)

    def test_qc35_empty_collection_404(self):
        listing = ('  @GetMapping ResponseEntity<List<String>> all() {\n    List<String> things = new ArrayList<>();\n'
                   '    if (things.isEmpty()) {\n      return new ResponseEntity<>(HttpStatus.NOT_FOUND);\n    }\n'
                   '    return ResponseEntity.ok(things); }')
        self.assertEqual(len(only(scan({"java/x/ThingController.java": CTRL.format(body=listing)}), "QC35")), 1)
        single = listing.replace("List<String> things = new ArrayList<>();", "Optional<String> things = Optional.empty();")
        self.assertFalse(only(scan({"java/x/ThingController.java": CTRL.format(body=single)}), "QC35"))


ENTITY_HDR = "package x;\nimport jakarta.persistence.*;\nimport jakarta.validation.constraints.*;\n"


class SweepFalseAlarmsTest(unittest.TestCase):
    """Patterns from the 13-project sweep that used to raise false alarms (or hide real ones)."""

    def test_entity_detected_above_annotation_with_braces(self):
        entity = (ENTITY_HDR + '@Entity\n@JsonIgnoreProperties(value = { "new", "id" })\n'
                  'public class Tag {\n  @Id Long id;\n  @Size(max = 20) String name;\n}\n')
        body = '  @PostMapping Tag create(@Valid @RequestBody Tag tag) { return tag; }'
        f = scan({"java/x/Tag.java": entity, "java/x/ThingController.java": CTRL.format(body=body)})
        self.assertTrue(only(f, "QC15"))  # bound straight to the entity: seen only if @Entity is read

    def test_entity_graph_is_not_a_request_dto(self):
        files = {
            "java/x/Account.java": ENTITY_HDR + "@Entity\npublic class Account {\n  @Id Long id;\n  @ManyToOne Owner owner;\n}\n",
            "java/x/Owner.java": ENTITY_HDR + ("@Entity\npublic class Owner {\n  @Id Long id;\n  @NotNull boolean active;\n"
                                               "  @OneToMany java.util.Set<Role> roles;\n}\n"),
            "java/x/Role.java": "package x;\nimport jakarta.validation.constraints.*;\npublic class Role {\n  @Size(max = 5) String name;\n}\n",
            "java/x/ThingController.java": CTRL.format(
                body='  @PostMapping Account create(@Valid @RequestBody Account a) { return a; }'),
        }
        f = scan(files)
        for rule in ("QC04", "QC06", "QC07"):
            self.assertFalse(only(f, rule), rule)

    def test_boolean_primitive_is_a_suggestion(self):
        dto = "package x;\npublic class Flags {\n  public boolean remember;\n  public int stars;\n}\n"
        body = '  @PostMapping String set(@RequestBody Flags flags) { return "x"; }'
        f = only(scan({"java/x/Flags.java": dto, "java/x/ThingController.java": CTRL.format(body=body)}), "QC07")
        self.assertEqual(sorted((x["severity"], x["message"].split(" is a primitive")[0].split()[-1]) for x in f),
                         [("suggestion", "remember"), ("warning", "stars")])

    def test_instant_parameters_parse_iso(self):
        body = '  @GetMapping List<String> since(@RequestParam java.time.Instant from) { return List.of(); }'
        self.assertFalse(only(scan({"java/x/ThingController.java": CTRL.format(body=body)}, boot="2.7.18"), "QC14"))
        dated = body.replace("java.time.Instant", "java.time.LocalDate")
        self.assertTrue(only(scan({"java/x/ThingController.java": CTRL.format(body=dated)}, boot="2.7.18"), "QC14"))

    def test_guarded_optional_is_not_a_bare_or_else_throw(self):
        svc = ("package x;\nimport org.springframework.stereotype.Service;\nimport java.util.Optional;\n@Service\n"
               "class Users {{\n  String check(Optional<String> existing) {{\n{line}\n    return \"ok\";\n  }}\n}}\n")
        guarded = '    if (existing.isPresent() && !existing.orElseThrow().isBlank()) { throw new IllegalStateException(); }'
        self.assertFalse(only(scan({"java/x/Users.java": svc.format(line=guarded)}), "QC16"))
        bare = "    String v = existing.orElseThrow();"
        self.assertTrue(only(scan({"java/x/Users.java": svc.format(line=bare)}), "QC16"))

    def test_login_password_and_hashed_password_columns(self):
        login = "package x;\nimport jakarta.validation.constraints.*;\npublic class LoginRequest {\n  @Size(max = 100) public String password;\n}\n"
        encoder = ("package x;\nimport org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;\n"
                   "class Enc { Object e = new BCryptPasswordEncoder(); }\n")
        body = '  @PostMapping String login(@Valid @RequestBody LoginRequest r) { return "t"; }'
        self.assertFalse(only(scan({"java/x/LoginRequest.java": login, "java/x/Enc.java": encoder,
                                    "java/x/ThingController.java": CTRL.format(body=body)}), "QC17"))
        user = ENTITY_HDR + '@Entity\npublic class User {\n  @Id Long id;\n  @Column(name = "password_hash", length = 60) String password;\n}\n'
        req = "package x;\npublic class UserRequest {\n  public String password;\n}\n"
        body = '  @PostMapping String create(@RequestBody UserRequest r) { return "x"; }'
        self.assertFalse(only(scan({"java/x/User.java": user, "java/x/UserRequest.java": req,
                                    "java/x/ThingController.java": CTRL.format(body=body)}), "QC20"))

if __name__ == "__main__":
    unittest.main()


class Boot4JacksonTest(unittest.TestCase):
    """Spring Boot 4 serves JSON with Jackson 3, whose defaults differ (QC06/QC07, QC36–QC38)."""

    RECORD = ("package x;\nimport jakarta.validation.constraints.*;\n"
              "public record Req(@Min(1) int parcels, @NotNull Status status) {}\n")
    ENUM = ("package x;\npublic enum Status {\n  A(\"Label a\");\n  private final String label;\n"
            "  Status(String l) { label = l; }\n  @Override public String toString() { return label; }\n}\n")
    CUSTOMIZER = ("package x;\nimport com.fasterxml.jackson.databind.PropertyNamingStrategies;\n"
                  "import org.springframework.boot.jackson2.autoconfigure.Jackson2ObjectMapperBuilderCustomizer;\n"
                  "import org.springframework.context.annotation.*;\n@Configuration\nclass JacksonConfig {\n"
                  "  @Bean Jackson2ObjectMapperBuilderCustomizer c() {\n"
                  "    return b -> b.propertyNamingStrategy(PropertyNamingStrategies.SNAKE_CASE);\n  }\n}\n")
    HANDLER = ("@PostMapping public Req create(@jakarta.validation.Valid @RequestBody Req r) { return r; }\n"
               "@GetMapping(path = \"/{id}\", version = \"2\") public Req get(@PathVariable long id) { return null; }")

    def files(self, config=None):
        f = {"java/x/Req.java": self.RECORD, "java/x/Status.java": self.ENUM,
             "java/x/JacksonConfig.java": self.CUSTOMIZER,
             "java/x/ThingController.java": CTRL.format(body=self.HANDLER)}
        if config is not None:
            f["resources/application.yml"] = config
        return f

    def test_shipping_app(self):
        f = check("boot4-jackson3-shipping")
        self.assertEqual(rules(f), collections.Counter({"QC36": 1, "QC37": 1, "QC38": 1, "QC07": 1}))
        self.assertEqual(at(f, "QC36", "JacksonConfig.java")[0]["severity"], "error")
        self.assertTrue(at(f, "QC37", "ShipmentStatus.java"))
        self.assertTrue(at(f, "QC07", "PriorityRequest.java"))     # setter-bound: still 0 when missing
        self.assertFalse(at(f, "QC07", "CreateShipmentRequest.java"))  # record: Jackson 3 rejects it

    def test_boot4_rules(self):
        f = scan(self.files("spring:\n  mvc:\n    apiversion:\n      use:\n        header: X-API-Version\n"),
                 boot="4.1.3")
        self.assertEqual(len(only(f, "QC36")), 1)
        self.assertEqual(len(only(f, "QC37")), 1)
        self.assertEqual(len(only(f, "QC38")), 1)
        self.assertFalse(only(f, "QC07"))

    def test_same_code_on_boot3(self):
        f = scan(self.files(), boot="3.5.6")
        self.assertFalse(only(f, "QC36") or only(f, "QC37") or only(f, "QC38"))
        self.assertEqual(len(only(f, "QC07")), 1)  # Jackson 2: a missing record primitive becomes 0

    def test_jackson2_defaults_and_preferred_mapper(self):
        f = scan(self.files("spring:\n  jackson:\n    use-jackson2-defaults: true\n"), boot="4.1.3")
        self.assertFalse(only(f, "QC37"))
        self.assertEqual(len(only(f, "QC07")), 1)
        self.assertEqual(len(only(f, "QC36")), 1)  # the Jackson 2 customizer still isn't used
        f = scan(self.files("spring.http.converters.preferred-json-mapper=jackson2\n"), boot="4.1.3")
        self.assertFalse(only(f, "QC36") or only(f, "QC37"))

    def test_default_version_quiets_qc38(self):
        cfg = "spring:\n  mvc:\n    apiversion:\n      default: 1\n      use:\n        header: X-API-Version\n"
        self.assertFalse(only(scan(self.files(cfg), boot="4.1.3"), "QC38"))

    def test_boot_version_sources(self):
        self.assertEqual(quick_check.boot_version(
            [("pom.xml", "<properties><spring-boot.version>4.1.1</spring-boot.version></properties>")]), (4, 1))
        self.assertEqual(quick_check.boot_version(
            [("gradle/libs.versions.toml", "[versions]\nspring-boot-plugin = \"4.2.0\"\n")]), (4, 2))
