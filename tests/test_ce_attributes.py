"""Unit tests for the CE collector attributes"""

# pylint: disable=W0703
# pylint: disable=R0904

import os
import sys
import unittest
import configparser

# setup system library path
pathname = os.path.realpath('../')
sys.path.insert(0, pathname)

from osg_configure.modules import ce_attributes
from osg_configure.modules.exceptions import SettingError
from osg_configure.modules.utilities import get_test_config

try:
    from osg_configure.modules import resourcecatalog
except ImportError:
    resourcecatalog = None
    print("resourcecatalog not found -- skipping some ce_attributes tests")


def read_test_config(name):
    configuration = configparser.ConfigParser()
    configuration.read(get_test_config(name))
    return configuration


class TestCEAttributes(unittest.TestCase):
    """
    Unit test class to test the ce_attributes module
    """

    def testBatchSystemsFromSiteInformation(self):
        """batch_systems in Site Information is case-insensitive and sorted"""
        configuration = configparser.ConfigParser()
        configuration.read_string("[Site Information]\nbatch_systems = slurm, Kubernetes, CONDOR\n")
        self.assertEqual(ce_attributes.get_batch_systems_from_config(configuration),
                         '"Condor,Kubernetes,SLURM"')

    def testKubernetesFromSiteInformation(self):
        configuration = read_test_config("ce_attributes/kubernetes_batch_systems.ini")
        self.assertEqual(ce_attributes.get_batch_systems_from_config(configuration),
                         '"Kubernetes"')

    def testKubernetesFromSection(self):
        configuration = read_test_config("ce_attributes/kubernetes_section.ini")
        self.assertEqual(ce_attributes.get_batch_systems_from_config(configuration),
                         '"Kubernetes"')

    def testDisabledSectionNotListed(self):
        configuration = configparser.ConfigParser()
        configuration.read_string("[Kubernetes]\nenabled = False\n[SLURM]\nenabled = True\n")
        self.assertEqual(ce_attributes.get_batch_systems_from_config(configuration),
                         '"SLURM"')

    def testUnknownBatchSystem(self):
        configuration = read_test_config("ce_attributes/unknown_batch_systems.ini")
        self.assertRaises(SettingError, ce_attributes.get_batch_systems_from_config, configuration)

    def testKubernetesAttributes(self):
        """A Kubernetes CE advertises its resource, resource group, batch system and resource catalog"""
        if not resourcecatalog:
            self.skipTest("No resourcecatalog")
        for config_file in ["ce_attributes/kubernetes_batch_systems.ini",
                            "ce_attributes/kubernetes_section.ini"]:
            configuration = read_test_config(config_file)
            attributes = ce_attributes.get_attributes(configuration)
            self.assertEqual(attributes["OSG_Resource"], '"KUBE_CE"', config_file)
            self.assertEqual(attributes["OSG_ResourceGroup"], '"KUBE_SITE"', config_file)
            self.assertEqual(attributes["OSG_BatchSystems"], '"Kubernetes"', config_file)
            self.assertIn('Name = "KUBE_CE"', attributes["OSG_ResourceCatalog"], config_file)

            attributes_str = ce_attributes.get_ce_attributes_str(configuration)
            self.assertIn("SCHEDD_ATTRS = $(SCHEDD_ATTRS), OSG_Resource, OSG_ResourceGroup, "
                          "OSG_BatchSystems, OSG_ResourceCatalog", attributes_str, config_file)


if __name__ == '__main__':
    unittest.main()
