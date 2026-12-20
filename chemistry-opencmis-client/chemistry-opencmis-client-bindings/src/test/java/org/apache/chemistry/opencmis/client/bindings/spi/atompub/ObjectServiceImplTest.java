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
package org.apache.chemistry.opencmis.client.bindings.spi.atompub;

import static org.junit.Assert.*;

import java.io.InputStream;
import java.util.Collections;

import org.apache.chemistry.opencmis.client.bindings.CmisBindingFactory;
import org.apache.chemistry.opencmis.client.bindings.impl.CmisBindingsHelper;
import org.apache.chemistry.opencmis.client.bindings.impl.SessionImpl;
import org.apache.chemistry.opencmis.client.bindings.spi.atompub.objects.AtomBase;
import org.apache.chemistry.opencmis.client.bindings.spi.atompub.objects.AtomEntry;
import org.apache.chemistry.opencmis.client.bindings.spi.http.Output;
import org.apache.chemistry.opencmis.client.bindings.spi.http.Response;
import org.apache.chemistry.opencmis.commons.PropertyIds;
import org.apache.chemistry.opencmis.commons.SessionParameter;
import org.apache.chemistry.opencmis.commons.data.ExtensionsData;
import org.apache.chemistry.opencmis.commons.definitions.TypeDefinition;
import org.apache.chemistry.opencmis.commons.enums.BaseTypeId;
import org.apache.chemistry.opencmis.commons.enums.CmisVersion;
import org.apache.chemistry.opencmis.commons.exceptions.CmisInvalidArgumentException;
import org.apache.chemistry.opencmis.commons.impl.UrlBuilder;
import org.apache.chemistry.opencmis.commons.impl.dataobjects.*;
import org.apache.chemistry.opencmis.commons.spi.RepositoryService;
import org.junit.Before;
import org.junit.Test;

public class ObjectServiceImplTest {
    private final SessionImpl session = new SessionImpl();
    private PropertiesImpl properties = new PropertiesImpl();
    private int discoveries;
    private int posts;
    private int lookups;

    private final ObjectServiceImpl service = new ObjectServiceImpl(session) {
        @Override
        public String loadLink(String repositoryId, String id, String rel, String type) {
            discoveries++;
            return "https://example.org/children";
        }

        @Override
        protected CmisVersion getCmisVersion(String repositoryId) {
            return CmisVersion.CMIS_1_1;
        }

        @Override
        protected Response post(UrlBuilder url, String contentType, Output writer) {
            posts++;
            return new Response(201, "Created", Collections.emptyMap(), null, null);
        }

        @Override
        protected <T extends AtomBase> T parse(InputStream stream, Class<T> clazz) {
            AtomEntry entry = new AtomEntry();
            entry.setId("created");
            return clazz.cast(entry);
        }
    };

    @Before
    public void configureCache() {
        session.put(SessionParameter.TYPE_DEFINITION_CACHE_CLASS, CmisBindingFactory.DEFAULT_TYPE_DEFINITION_CACHE_CLASS);
    }

    private String create(BaseTypeId operation) {
        return switch (operation) {
        case CMIS_DOCUMENT -> service.createDocument("repo", properties, "parent", null, null, null, null, null, null);
        case CMIS_FOLDER -> service.createFolder("repo", properties, "parent", null, null, null, null);
        case CMIS_POLICY -> service.createPolicy("repo", properties, "parent", null, null, null, null);
        case CMIS_ITEM -> service.createItem("repo", properties, "parent", null, null, null, null);
        default -> throw new AssertionError(operation);
        };
    }

    private void checkSubtype(AbstractTypeDefinition type, BaseTypeId base, BaseTypeId incompatible) {
        type.setBaseTypeId(base);
        type.setId("custom:" + base.name());
        properties = new PropertiesImpl();
        CmisBindingsHelper.getTypeDefinitionCache(session).put("repo", type);
        properties.addProperty(new PropertyIdImpl(PropertyIds.OBJECT_TYPE_ID, type.getId()));
        int before = posts;
        assertThrows(CmisInvalidArgumentException.class, () -> create(incompatible));
        assertEquals(before, discoveries);
        assertEquals(before, posts);
        assertEquals("created", create(base));
        assertEquals(before + 1, posts);
    }

    @Test
    public void cachedSubtypesOnlyReachTheirOwnCreateOperation() {
        checkSubtype(new DocumentTypeDefinitionImpl(), BaseTypeId.CMIS_DOCUMENT, BaseTypeId.CMIS_FOLDER);
        checkSubtype(new FolderTypeDefinitionImpl(), BaseTypeId.CMIS_FOLDER, BaseTypeId.CMIS_DOCUMENT);
        checkSubtype(new PolicyTypeDefinitionImpl(), BaseTypeId.CMIS_POLICY, BaseTypeId.CMIS_ITEM);
        checkSubtype(new ItemTypeDefinitionImpl(), BaseTypeId.CMIS_ITEM, BaseTypeId.CMIS_POLICY);
    }

    @Test
    public void coldCacheResolvesOnceBeforeRejectingFolder() {
        properties.addProperty(new PropertyIdImpl(PropertyIds.OBJECT_TYPE_ID, "custom:report"));
        session.put(CmisBindingsHelper.SPI_OBJECT, new CmisAtomPubSpi(session) {
            @Override
            public RepositoryService getRepositoryService() {
                return new RepositoryServiceImpl(session) {
                    @Override
                    public TypeDefinition getTypeDefinition(String repositoryId, String typeId, ExtensionsData extension) {
                        lookups++;
                        assertEquals("repo", repositoryId);
                        assertEquals("custom:report", typeId);
                        DocumentTypeDefinitionImpl type = new DocumentTypeDefinitionImpl();
                        type.setId(typeId);
                        type.setBaseTypeId(BaseTypeId.CMIS_DOCUMENT);
                        return type;
                    }
                };
            }
        }, true);
        assertThrows(CmisInvalidArgumentException.class, () -> create(BaseTypeId.CMIS_FOLDER));
        assertThrows(CmisInvalidArgumentException.class, () -> create(BaseTypeId.CMIS_FOLDER));
        assertEquals(1, lookups);
        assertEquals(0, discoveries);
        assertEquals(0, posts);
    }

    @Test
    public void missingKeyAndEmptyValueKeepExistingBehavior() {
        assertThrows(CmisInvalidArgumentException.class, () -> create(BaseTypeId.CMIS_FOLDER));
        assertEquals(0, discoveries);
        properties.addProperty(new PropertyIdImpl(PropertyIds.OBJECT_TYPE_ID, ""));
        assertEquals("created", create(BaseTypeId.CMIS_FOLDER));
        assertEquals(1, posts);
    }
}
