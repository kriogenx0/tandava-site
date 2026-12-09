IMAGE := tandava-site
NAME  := tandava-site
PORT  ?= 8080

.PHONY: build run dev stop logs test report report-test rules rules-check

build:
	docker build -t $(IMAGE) .

# Serve the built image at http://localhost:$(PORT)
run: build stop
	docker run -d --rm --name $(NAME) -p $(PORT):80 $(IMAGE)
	@echo "Tandava is running at http://localhost:$(PORT)"

# Same, but serves this folder directly so edits show up on refresh
dev: build stop
	docker run -d --rm --name $(NAME) -p $(PORT):80 \
		-v "$(CURDIR)":/usr/share/nginx/html:ro $(IMAGE)
	@echo "Tandava (live files) is running at http://localhost:$(PORT)"

stop:
	-@docker rm -f $(NAME) >/dev/null 2>&1

logs:
	docker logs -f $(NAME)

# Build the image, serve it, and check pages, redirects, the 404 page, the
# sitemap and every internal and outbound link (test/site.sh).
# SKIP_OUTBOUND=1 skips the outbound links when offline.
test: report-test run
	@for i in $$(seq 1 20); do curl -fsS -o /dev/null http://localhost:$(PORT)/ && break; sleep 1; done
	@test/site.sh http://localhost:$(PORT); code=$$?; $(MAKE) -s stop; exit $$code

# Weekly analytics email (ops/weekly_report.py; the Weekly report workflow
# sends it every Monday). `make report` prints it without sending; it needs
# UMAMI_USERNAME and UMAMI_PASSWORD in the environment (see ops/.env.example).
report-test:
	python3 -m unittest discover ops

report:
	DRY_RUN=1 python3 ops/weekly_report.py

##@ Agent rules

AGENT_RULES ?= $(HOME)/Sites/agent-rules

rules: ## Sync shared agent rules from agent-rules into docs/rules/
	@$(AGENT_RULES)/bin/agent-rules sync "$(CURDIR)"

rules-check: ## Show what `make rules` would change (exit 1 if anything)
	@$(AGENT_RULES)/bin/agent-rules check "$(CURDIR)"
