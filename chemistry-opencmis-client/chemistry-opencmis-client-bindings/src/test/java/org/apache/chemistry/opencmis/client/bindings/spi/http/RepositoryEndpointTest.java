/*
 * Licensed to the Apache Software Foundation (ASF) under one
 * or more contributor license agreements.  See the NOTICE file
 * distributed with this work for additional information
 * regarding copyright ownership.  The ASF licenses this file
 * to you under the Apache License, Version 2.0 (the
 * "License"); you may not use this file except in compliance
 * with the License.  You may obtain a copy of the License at
 *
 * http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing,
 * software distributed under the License is distributed on an
 * "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
 * KIND, either express or implied.  See the License for the
 * specific language governing permissions and limitations
 * under the License.
 */
package org.apache.chemistry.opencmis.client.bindings.spi.http;

import static org.junit.Assert.*;

import org.junit.Test;

import org.apache.chemistry.opencmis.client.bindings.impl.SessionImpl;
import org.apache.chemistry.opencmis.commons.SessionParameter;

public class RepositoryEndpointTest {
    private final SessionImpl session = new SessionImpl();

    @Test
    public void allowsOnlyConfiguredWsdl() {
        String wsdl = "https://example.org/RepositoryService?wsdl";
        session.put(SessionParameter.BINDING_TYPE, "webservices");
        session.put(SessionParameter.WEBSERVICES_REPOSITORY_SERVICE, wsdl);
        assertEquals(wsdl, RepositoryEndpoint.checked(wsdl, session));
        assertThrows(IllegalArgumentException.class, () -> RepositoryEndpoint.checked(wsdl + "2", session));
    }

    @Test
    public void acceptsEquivalentOrigin() {
        session.put(SessionParameter.ATOMPUB_URL, "https://example.org/cmis");
        String url = "https://EXAMPLE.org:443/object?id=1";
        assertEquals("https://example.org/object?id=1", RepositoryEndpoint.checked(url, session));
    }

    @Test
    public void restrictsBrowserLinksToConfiguredOrigin() {
        session.put(SessionParameter.BINDING_TYPE, "browser");
        session.put(SessionParameter.BROWSER_URL, "https://example.org/browser");
        for (String url : new String[] {"https://other.invalid/", "http://example.org/", "https://example.org:9000/"}) {
            assertThrows(IllegalArgumentException.class, () -> RepositoryEndpoint.checked(url, session));
        }
    }
}
