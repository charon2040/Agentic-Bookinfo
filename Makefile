.PHONY: doctor test build build-multiarch dev-up secrets deploy port-forward reset clean

IMAGES := web-ui agent-harness mcp-business-gateway mcp-ops-gateway \
	sre-agent productpage-agent reviews-agent

REQUIRED_TOOLS := node python3 docker kubectl istioctl

doctor:
	@echo "Checking local development tools..."
	@missing=0; \
	for tool in $(REQUIRED_TOOLS); do \
		if command -v $$tool >/dev/null 2>&1; then \
			printf "  ok   %s -> %s\n" "$$tool" "$$(command -v $$tool)"; \
		else \
			printf "  miss %s\n" "$$tool"; \
			missing=1; \
		fi; \
	done; \
	if [ "$$missing" -ne 0 ]; then \
		echo "Missing required tools. Install them, then rerun make doctor."; \
		exit 1; \
	fi

test:
	python3 -m pytest tests/tools -q

build:
	@for svc in $(IMAGES); do \
		docker buildx build --platform linux/arm64 \
			-t agentic-bookinfo/$$svc:v1.0.0 services/$$svc --load; \
	done

build-multiarch:
	@for svc in $(IMAGES); do \
		docker buildx build --platform linux/amd64,linux/arm64 \
			-t agentic-bookinfo/$$svc:v1.0.0 services/$$svc --push; \
	done

dev-up:
	./scripts/dev-up.sh

secrets:
	./scripts/load-secrets.sh

deploy: secrets
	helm upgrade --install agentic-bookinfo deploy/chart \
		-n bookinfo --create-namespace -f deploy/chart/values.yaml

port-forward:
	kubectl port-forward -n bookinfo svc/web-ui 8088:80

reset:
	./scripts/demo-reset.sh

clean:
	helm uninstall agentic-bookinfo -n bookinfo
