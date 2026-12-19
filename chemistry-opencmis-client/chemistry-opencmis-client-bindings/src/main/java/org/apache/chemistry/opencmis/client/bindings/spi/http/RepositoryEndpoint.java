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

import java.net.URI;
import java.util.function.Function;

import org.apache.chemistry.opencmis.commons.impl.IOUtils;
import org.apache.chemistry.opencmis.commons.impl.UrlBuilder;

import org.apache.chemistry.opencmis.client.bindings.spi.BindingSession;
import org.apache.chemistry.opencmis.commons.SessionParameter;

/** Only follow repository links within the configured binding origin. */
final class RepositoryEndpoint {
    private static final String[] WSDL_KEYS = {
        SessionParameter.WEBSERVICES_REPOSITORY_SERVICE, SessionParameter.WEBSERVICES_NAVIGATION_SERVICE,
        SessionParameter.WEBSERVICES_OBJECT_SERVICE, SessionParameter.WEBSERVICES_VERSIONING_SERVICE,
        SessionParameter.WEBSERVICES_DISCOVERY_SERVICE, SessionParameter.WEBSERVICES_RELATIONSHIP_SERVICE,
        SessionParameter.WEBSERVICES_MULTIFILING_SERVICE, SessionParameter.WEBSERVICES_POLICY_SERVICE,
        SessionParameter.WEBSERVICES_ACL_SERVICE
    };

    private RepositoryEndpoint() {
    }

    /** Follow only validated GET redirects. Other responses remain available to callers. */
    static Response get(UrlBuilder initial, BindingSession session, Function<UrlBuilder, Response> send) {
        UrlBuilder current = initial;
        for (int count = 0; ; count++) {
            Response response = send.apply(current);
            int status = response.getResponseCode();
            if (count >= 5 || (status != 301 && status != 302 && status != 303 && status != 307 && status != 308)) {
                return response;
            }
            String location = response.getLocactionHeader();
            if (location == null || location.isBlank()) {
                return response;
            }
            try {
                URI source = parse(current.toString());
                URI destination = location.startsWith("?")
                        ? URI.create(current.toString().split("[?]", 2)[0] + location) : source.resolve(location);
                if (!sameOrigin(source, parse(destination.toString()))) {
                    return response;
                }
                current = new UrlBuilder(checked(destination.toString(), session));
            } catch (IllegalArgumentException invalid) {
                return response;
            }
            IOUtils.closeQuietly(response.getStream());
        }
    }

    private static boolean sameOrigin(URI origin, URI target) {
        return origin.getScheme().equalsIgnoreCase(target.getScheme())
                && origin.getHost().equalsIgnoreCase(target.getHost()) && port(origin) == port(target);
    }

    static String checked(String url, BindingSession session) {
        Object binding = session.get(SessionParameter.BINDING_TYPE);
        if ("webservices".equals(binding)) {
            // SOAP uses this transport to download the configured WSDL documents.
            for (String service : WSDL_KEYS) {
                Object configured = session.get(service);
                if (url.equals(configured)) {
                    return parse((String) configured).toString();
                }
            }
            throw new IllegalArgumentException("Unconfigured WSDL URL");
        }
        String key = "browser".equals(binding)
                ? SessionParameter.BROWSER_URL : SessionParameter.ATOMPUB_URL;
        Object endpoint = session.get(key);
        if (!(endpoint instanceof String)) {
            throw new IllegalArgumentException("Missing configured repository endpoint");
        }
        URI origin = parse((String) endpoint);
        URI target = parse(url);
        if (!sameOrigin(origin, target)) {
            throw new IllegalArgumentException("Unexpected repository origin");
        }
        // Build the authority only from trusted configuration, never a repository link.
        String path = target.getRawPath();
        String query = target.getRawQuery();
        return origin.getScheme() + "://" + origin.getRawAuthority() + "/"
                + (path.isEmpty() ? "" : path.substring(1)) + (query == null ? "" : "?" + query);
    }

    private static URI parse(String value) {
        URI uri = URI.create(value);
        if (uri.getHost() == null || uri.getRawUserInfo() != null || uri.getRawFragment() != null
                || !("http".equalsIgnoreCase(uri.getScheme()) || "https".equalsIgnoreCase(uri.getScheme()))) {
            throw new IllegalArgumentException("Invalid repository URL");
        }
        return uri;
    }

    private static int port(URI uri) {
        return uri.getPort() < 0 ? ("https".equalsIgnoreCase(uri.getScheme()) ? 443 : 80) : uri.getPort();
    }
}
