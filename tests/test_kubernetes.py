"""Unit tests to test kubernetes configuration"""

# pylint: disable=W0703
# pylint: disable=R0904

import os
import sys
import unittest
import configparser
import logging

# setup system library path
pathname = os.path.realpath('../')
sys.path.insert(0, pathname)

from osg_configure.configure_modules import kubernetes
from osg_configure.modules.utilities import get_test_config

global_logger = logging.getLogger(__name__)
global_logger.addHandler(logging.NullHandler())


class TestKubernetes(unittest.TestCase):
    """
    Unit test class to test KubernetesConfiguration class
    """

    def testParsing(self):
        """
        Test configuration parsing
        """

        config_file = get_test_config("kubernetes/kubernetes1.ini")
        configuration = configparser.ConfigParser()
        configuration.read(config_file)

        settings = kubernetes.KubernetesConfiguration(logger=global_logger)
        try:
            settings.parse_configuration(configuration)
        except Exception as e:
            self.fail("Received exception while parsing configuration: %s" % e)

        self.assertTrue(settings.enabled, "Kubernetes section should be enabled")
        attributes = settings.get_attributes()
        self.assertEqual(attributes, {'OSG_JOB_MANAGER': 'Kubernetes'})

    def testParsingDisabled(self):
        """
        Test Kubernetes section parsing when set to disabled
        """

        config_file = get_test_config("kubernetes/kubernetes_disabled.ini")
        configuration = configparser.ConfigParser()
        configuration.read(config_file)

        settings = kubernetes.KubernetesConfiguration(logger=global_logger)
        try:
            settings.parse_configuration(configuration)
        except Exception as e:
            self.fail("Received exception while parsing configuration: %s" % e)

        attributes = settings.get_attributes()
        self.assertEqual(len(attributes), 0,
                         "Disabled configuration should have no attributes")
        self.assertEqual(settings.enabled_services(), set(),
                         "Disabled configuration should have no services")

    def testParsingIgnored(self):
        """
        Test Kubernetes section parsing when set to Ignore
        """

        config_file = get_test_config("kubernetes/ignored.ini")
        configuration = configparser.ConfigParser()
        configuration.read(config_file)

        settings = kubernetes.KubernetesConfiguration(logger=global_logger)
        try:
            settings.parse_configuration(configuration)
        except Exception as e:
            self.fail("Received exception while parsing configuration: %s" % e)

        self.assertTrue(settings.ignored, "Kubernetes section should be ignored")
        attributes = settings.get_attributes()
        self.assertEqual(len(attributes), 0,
                         "Ignored configuration should have no attributes")

    def testMissingSection(self):
        """
        Test parsing a configuration without a Kubernetes section
        """

        configuration = configparser.ConfigParser()

        settings = kubernetes.KubernetesConfiguration(logger=global_logger)
        try:
            settings.parse_configuration(configuration)
        except Exception as e:
            self.fail("Received exception while parsing configuration: %s" % e)

        self.assertFalse(settings.enabled, "Missing section should not be enabled")
        self.assertEqual(settings.get_attributes(), {})

    def testValidSettings(self):
        """
        Test the check_attributes function to see if it works on valid settings
        """
        config_file = get_test_config("kubernetes/kubernetes1.ini")
        configuration = configparser.ConfigParser()
        configuration.read(config_file)

        settings = kubernetes.KubernetesConfiguration(logger=global_logger)
        try:
            settings.parse_configuration(configuration)
        except Exception as e:
            self.fail("Received exception while parsing configuration: %s" % e)

        attributes = settings.get_attributes()
        self.assertTrue(settings.check_attributes(attributes),
                        "Correct settings incorrectly flagged as invalid")

    def testServiceList(self):
        """
        Test to make sure right services get returned
        """

        config_file = get_test_config("kubernetes/kubernetes1.ini")
        configuration = configparser.ConfigParser()
        configuration.read(config_file)

        settings = kubernetes.KubernetesConfiguration(logger=global_logger)
        try:
            settings.parse_configuration(configuration)
        except Exception as e:
            self.fail("Received exception while parsing configuration: %s" % e)

        services = settings.enabled_services()
        expected_services = {'condor-ce'}
        self.assertEqual(services, expected_services,
                         "List of enabled services incorrect, " +
                         "got %s but expected %s" % (services, expected_services))

    def testServiceListNoGateway(self):
        """
        Test that no services are needed if the HTCondor-CE gateway is disabled
        """

        config_file = get_test_config("kubernetes/kubernetes1.ini")
        configuration = configparser.ConfigParser()
        configuration.read(config_file)
        configuration.add_section('Gateway')
        configuration.set('Gateway', 'htcondor_gateway_enabled', 'False')

        settings = kubernetes.KubernetesConfiguration(logger=global_logger)
        try:
            settings.parse_configuration(configuration)
        except Exception as e:
            self.fail("Received exception while parsing configuration: %s" % e)

        self.assertEqual(settings.enabled_services(), set())


if __name__ == '__main__':
    console = logging.StreamHandler()
    console.setLevel(logging.ERROR)
    global_logger.addHandler(console)
    unittest.main()
