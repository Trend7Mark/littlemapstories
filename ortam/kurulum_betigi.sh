#!/bin/bash
# Copy of the cloud environment setup script (Default environment). Edit it there; this file is only a record.
# context-mode plugin needs Node 24.15+; make node 24 the default node
if [ -x /opt/node24/bin/node ] && [ -e /opt/node22/bin/node ] && [ ! -L /opt/node22/bin/node ]; then
  mv /opt/node22/bin/node /opt/node22/bin/node.v22
  ln -s /opt/node24/bin/node /opt/node22/bin/node
fi
node -v
claude plugin marketplace add mksglu/context-mode || true
claude plugin install context-mode@context-mode || true
